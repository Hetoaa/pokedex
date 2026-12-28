from clients.pokeapi import (
    get_pokemon_from_api,
    get_species_from_api,
    get_type_from_api,
    get_evolution_chain_from_api,
    get_attack_from_api,
)
from repositories.attack_repository import get_attack_by_id, save_attack, save_pokemon_attack
from repositories.evolution_repository import save_evolution, get_pokemon_before, get_pokemon_after
from repositories.pokemon_repository import get_pokemon_by_number, save_pokemon
from repositories.type_repository import get_type_by_name, save_type
from schemas.attack import Attack
from schemas.pokemon import Pokemon, PokemonType

MAX_POKEMON = 151 

class PokemonDejaScanne(Exception):
    pass

class PokemonInexistant(Exception):
    pass

def get_name_fr(names, original_name):
    for entry in names:
        if entry["language"]["name"] == "fr":
            return entry["name"]
    return original_name

def get_number_url(url):
    return int(url.rstrip("/").split("/")[-1])

def get_type_fr(connexion, type_name):
    type_db = get_type_by_name(connexion, type_name)
    if type_db:
        return type_db["name_fr"]

    data = get_type_from_api(type_name)
    pokemon_type = PokemonType(
        id=data["id"],
        name=data["name"],
        name_fr=get_name_fr(data["names"], data["name"]),
    )
    save_type(connexion, pokemon_type.model_dump())
    return pokemon_type.name_fr

def get_evolves_from_number(species):
    parent = species["evolves_from_species"]
    if parent is None:
        return None
    parent_number = get_number_url(parent["url"])
    return parent_number if parent_number <= MAX_POKEMON else None


def add_evolutions(connexion, chain):
    from_number = get_number_url(chain["species"]["url"])
    for evolution in chain["evolves_to"]:
        to_number = get_number_url(evolution["species"]["url"])
        if from_number <= MAX_POKEMON and to_number <= MAX_POKEMON:
            save_evolution(connexion, from_number, to_number)
        add_evolutions(connexion, evolution)


def get_evolutions(connexion, number):
    pokemon = get_pokemon_by_number(connexion, number)
    evolutions = []
    for after in get_pokemon_after(connexion, number):
        evolutions.append(get_evolutions(connexion, after))
    return {
        "number": number,
        "name": pokemon.name_fr if pokemon else "?",
        "evolutions": evolutions
    }

def get_all_evolutions(connexion, number):
    before = get_pokemon_before(connexion, number)
    while before is not None:
        number = before
        before = get_pokemon_before(connexion, number)
    return get_evolutions(connexion, number)

def get_new_attacks(connexion, moves):
    new_attacks = []
    for move in moves:
        attack_id = get_number_url(move["move"]["url"])
        if get_attack_by_id(connexion, attack_id) is None:
            new_attacks.append(get_attack_from_api(attack_id))
    return new_attacks

def add_attacks(connexion, number, moves, new_attacks):
    for data in new_attacks:
        attack = Attack(
            id=data["id"],
            name=data["name"],
            name_fr=get_name_fr(data["names"], data["name"]),
            type=get_type_fr(connexion, data["type"]["name"]),
            power=data["power"],
            accuracy=data["accuracy"],
            pp=data["pp"],
        )
        save_attack(connexion, attack.model_dump())

    for move in moves:
        attack_id = get_number_url(move["move"]["url"])
        save_pokemon_attack(connexion, number, attack_id)

def scan_pokemon(connexion, number):
    if not 1 <= number <= MAX_POKEMON:
        raise PokemonInexistant()

    if get_pokemon_by_number(connexion, number) is not None:
        raise PokemonDejaScanne()

    data = get_pokemon_from_api(number)
    species = get_species_from_api(number)
    chain_id = get_number_url(species["evolution_chain"]["url"])
    data_evolution = get_evolution_chain_from_api(chain_id)
    new_attacks = get_new_attacks(connexion, data["moves"])

    pokemon = Pokemon(
        number=data["id"],
        name=data["name"],
        name_fr=get_name_fr(species["names"], data["name"]),
        types=[get_type_fr(connexion, t["type"]["name"]) for t in data["types"]],
        image_url=data["sprites"]["front_default"] or "",
        height=data["height"] * 10,     #en cm
        weight=data["weight"] * 100,    #en g
        evolves_from_number=get_evolves_from_number(species),
    )

    save_pokemon(connexion, pokemon.model_dump())
    add_evolutions(connexion, data_evolution["chain"])
    add_attacks(connexion, number, data["moves"], new_attacks)
    return pokemon
