from repositories.pokemon_repository import get_pokemon_by_number


def get_attack_by_id(connexion, attack_id):
    cursor = connexion.cursor()
    cursor.execute("SELECT * FROM attacks WHERE id = ?", (attack_id,))
    row = cursor.fetchone()
    return dict(row) if row else None


def save_attack(connexion, attack):
    cursor = connexion.cursor()
    cursor.execute(
        """
        INSERT INTO attacks (id, name, name_fr, type, power, accuracy, pp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            attack["id"],
            attack["name"],
            attack["name_fr"],
            attack["type"],
            attack["power"],
            attack["accuracy"],
            attack["pp"],
        ),
    )


def save_pokemon_attack(connexion, pokemon_id, attack_id):
    cursor = connexion.cursor()
    cursor.execute(
        "INSERT INTO pokemon_attacks (pokemon_id, attack_id) VALUES (?, ?)",
        (pokemon_id, attack_id),
    )


def get_attacks_by_pokemon(connexion, number):
    cursor = connexion.cursor()
    cursor.execute(
        """
        SELECT attacks.* FROM attacks
        JOIN pokemon_attacks ON pokemon_attacks.attack_id = attacks.id
        WHERE pokemon_attacks.pokemon_id = ?
        ORDER BY attacks.id
        """,
        (number,),
    )
    rows = cursor.fetchall()
    attacks = []
    for row in rows:
        attacks.append(dict(row))
    return attacks


def get_pokemons_by_attack(connexion, attack_id):
    cursor = connexion.cursor()
    cursor.execute(
        "SELECT pokemon_id FROM pokemon_attacks WHERE attack_id = ? ORDER BY pokemon_id",
        (attack_id,),
    )
    rows = cursor.fetchall()
    pokemons = []
    for row in rows:
        pokemons.append(get_pokemon_by_number(connexion, row["pokemon_id"]))
    return pokemons
