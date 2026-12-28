from typing import List, Optional
import requests
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from core.security import verify_token
from db.database import get_connection
from repositories.attack_repository import (
    get_attack_by_id,
    get_attacks_by_pokemon,
    get_pokemons_by_attack,
)
from repositories.ball_repository import get_all_balls
from repositories.pokemon_repository import (
    get_pokemon_by_number,
    get_all_pokemons,
    get_tallest,
    get_heaviest,
    get_highest_number,
)
from schemas.attack import Attack
from schemas.ball import Ball
from schemas.pokemon import Pokemon, PokemonEvolution
from services.ball_service import scan_balls
from services.pokemon_service import (
    scan_pokemon,
    get_all_evolutions,
    PokemonDejaScanne,
    PokemonInexistant,
)

app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def getHealth():
    return {"status": "ok"}

@app.get("/pokemons", response_model=List[Pokemon])
def getPokemons(connexion=Depends(get_connection)):
    return get_all_pokemons(connexion)


@app.get("/pokemons/{number}", response_model=Pokemon)
def getPokemon(number: int, connexion=Depends(get_connection)):
    pokemon = get_pokemon_by_number(connexion, number)
    if pokemon is None:
        raise HTTPException(status_code=404, detail="Pokémon non enregistré dans le Pokédex")
    return pokemon

@app.get("/pokemons/{number}/scan", response_model=Pokemon, dependencies=[Depends(verify_token)])
def scanPokemon(number: int, connexion=Depends(get_connection)):
    try:
        return scan_pokemon(connexion, number)
    except PokemonDejaScanne:
        raise HTTPException(status_code=404, detail="Pokémon déjà enregistré dans le Pokédex")
    except PokemonInexistant:
        raise HTTPException(status_code=404, detail="Pokémon introuvable (numéros 1 à 151)")
    except requests.HTTPError as error:
        if error.response is not None and error.response.status_code == 404:
            raise HTTPException(status_code=404, detail="Pokémon introuvable sur PokéAPI")
        raise HTTPException(status_code=502, detail="Erreur de PokéAPI")
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="PokéAPI indisponible")

@app.get("/pokemons/{number}/evolutions", response_model=PokemonEvolution)
def getEvolutions(number: int, connexion=Depends(get_connection)):
    if get_pokemon_by_number(connexion, number) is None:
        raise HTTPException(status_code=404, detail="Pokémon non enregistré dans le Pokédex")
    return get_all_evolutions(connexion, number)

@app.get("/pokemons/{number}/attacks", response_model=List[Attack])
def getAttacks(number: int, connexion=Depends(get_connection)):
    if get_pokemon_by_number(connexion, number) is None:
        raise HTTPException(status_code=404, detail="Pokémon non enregistré dans le Pokédex")
    return get_attacks_by_pokemon(connexion, number)

@app.get("/attacks/{attack_id}/pokemons", response_model=List[Pokemon])
def getAttackPokemons(attack_id: int, connexion=Depends(get_connection)):
    if get_attack_by_id(connexion, attack_id) is None:
        raise HTTPException(status_code=404, detail="Attaque non enregistrée")
    return get_pokemons_by_attack(connexion, attack_id)

@app.get("/balls/scan", response_model=List[Ball])
def scanBalls(connexion=Depends(get_connection)):
    try:
        return scan_balls(connexion)
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="PokéAPI indisponible")

@app.get("/balls", response_model=List[Ball])
def getBalls(connexion=Depends(get_connection)):
    return get_all_balls(connexion)

@app.get("/stats")
def getStats(connexion=Depends(get_connection)):
    pokemon_number = len(get_all_pokemons(connexion))
    pokemon_unknown = 151 - pokemon_number
    pokemon_pourcentage = round((pokemon_number / 151) * 100, 1)
    return {
        "discovered": pokemon_number,
        "remaining": pokemon_unknown,
        "completion_percentage": pokemon_pourcentage
    }

@app.get("/stats/types")
def getStats_types(connexion=Depends(get_connection)):
    pokemons = get_all_pokemons(connexion)
    types_count = {}
    for pokemon in pokemons:
        for type in pokemon.types:
            if type not in types_count:
                types_count[type] = 0
            types_count[type] += 1
    return types_count

@app.get("/stats/records")
def getStats_records(connexion=Depends(get_connection)):
    return {
        "tallest": get_tallest(connexion),
        "heaviest": get_heaviest(connexion),
        "highest_number": get_highest_number(connexion)
    }

@app.get("/search")
def searchPokemons(name: Optional[str] = None,
                   type: Optional[str] = None,
                   min_height: Optional[int] = None,
                   max_height: Optional[int] = None,
                   min_weight: Optional[float] = None,
                   max_weight: Optional[float] = None,
                   connexion=Depends(get_connection)):

    pokemons = get_all_pokemons(connexion)
    if name:
        pokemons = [p for p in pokemons if name.lower() in p.name_fr.lower()]
    if type:
        pokemons = [p for p in pokemons if type in p.types]
    if min_height is not None:
        pokemons = [p for p in pokemons if p.height >= min_height]
    if max_height is not None:
        pokemons = [p for p in pokemons if p.height <= max_height]
    #kg en g
    if min_weight is not None:
        pokemons = [p for p in pokemons if p.weight >= min_weight * 1000]
    if max_weight is not None:
        pokemons = [p for p in pokemons if p.weight <= max_weight * 1000]

    results = []
    for p in pokemons:
        results.append({
            "number": p.number,
            "name_fr": p.name_fr,
            "types": p.types,
            "height": p.height,
            "weight": p.weight
        })
    return {"count": len(results), "results": results}
