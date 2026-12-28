def get_type_by_name(connexion, name):
    cursor = connexion.cursor()
    cursor.execute("SELECT * FROM pokemon_types WHERE name = ?", (name,))
    row = cursor.fetchone()
    return dict(row) if row else None


def save_type(connexion, pokemon_type):
    cursor = connexion.cursor()
    cursor.execute(
        "INSERT OR IGNORE INTO pokemon_types (id, name, name_fr) VALUES (?, ?, ?)",
        (pokemon_type["id"], pokemon_type["name"], pokemon_type["name_fr"]),
    )
