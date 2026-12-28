import json
from schemas.pokemon import Pokemon


def get_pokemon_by_number(connexion, number):
    cursor = connexion.cursor()
    cursor.execute("SELECT * FROM pokemon WHERE number = ?", (number,))
    row = cursor.fetchone()
    if row is None:
        return None
    pokemon = Pokemon(
        number = row["number"],
        name = row["name"],
        name_fr = row["name_fr"],
        types = json.loads(row["types"]),
        image_url = row["image_url"],
        height = row["height"],
        weight = row["weight"],
        evolves_from_number = row["evolves_from_number"]
    )
    return pokemon


def get_all_pokemons(connexion):
    cursor = connexion.cursor()
    cursor.execute("SELECT * FROM pokemon ORDER BY number")
    rows = cursor.fetchall()
    all_pokemons = []
    for row in rows:
        all_pokemons.append(Pokemon(
            number = row["number"],
            name = row["name"],
            name_fr = row["name_fr"],
            types = json.loads(row["types"]),
            image_url = row["image_url"],
            height = row["height"],
            weight = row["weight"],
            evolves_from_number = row["evolves_from_number"]
        ))
    return all_pokemons


def get_tallest(connexion):
    cursor = connexion.cursor()
    cursor.execute("SELECT number, name_fr, height FROM pokemon ORDER BY height DESC LIMIT 1")
    row = cursor.fetchone()
    return dict(row) if row else None


def get_heaviest(connexion):
    cursor = connexion.cursor()
    cursor.execute("SELECT number, name_fr, weight FROM pokemon ORDER BY weight DESC LIMIT 1")
    row = cursor.fetchone()
    return dict(row) if row else None


def get_highest_number(connexion):
    cursor = connexion.cursor()
    cursor.execute("SELECT number, name_fr FROM pokemon ORDER BY number DESC LIMIT 1")
    row = cursor.fetchone()
    return dict(row) if row else None


def save_pokemon(connexion, pokemon):
    cursor = connexion.cursor()
    cursor.execute(
        """
        INSERT INTO pokemon
        (number, name, name_fr, types, image_url, height, weight, evolves_from_number)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            pokemon["number"],
            pokemon["name"],
            pokemon["name_fr"],
            json.dumps(pokemon["types"], ensure_ascii=False), #Permet de mettre le type sous forme de texte et ascii pour les caractères
            pokemon["image_url"],
            pokemon["height"],
            pokemon["weight"],
            pokemon["evolves_from_number"],
        ),
    )
