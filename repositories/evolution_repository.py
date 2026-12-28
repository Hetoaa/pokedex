def save_evolution(connexion, from_number, to_number):
    cursor = connexion.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO pokemon_evolutions (from_number, to_number) VALUES (?, ?)",
        (from_number, to_number),
    )


def get_pokemon_before(connexion, number):
    cursor = connexion.cursor()
    cursor.execute("SELECT from_number FROM pokemon_evolutions WHERE to_number = ?", (number,))
    row = cursor.fetchone()
    return row["from_number"] if row else None


def get_pokemon_after(connexion, number):
    cursor = connexion.cursor()
    cursor.execute(
        "SELECT to_number FROM pokemon_evolutions WHERE from_number = ? ORDER BY to_number",
        (number,),
    )
    rows = cursor.fetchall()
    return [row["to_number"] for row in rows]
