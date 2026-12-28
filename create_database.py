import sqlite3

from db.database import DB_PATH

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS pokemon (
    number INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    name_fr TEXT NOT NULL,
    types TEXT NOT NULL,
    image_url TEXT NOT NULL,
    height INTEGER NOT NULL,
    weight INTEGER NOT NULL,
    evolves_from_number INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS pokemon_types (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    name_fr TEXT NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS pokemon_evolutions (
    from_number INTEGER NOT NULL,
    to_number INTEGER NOT NULL,
    PRIMARY KEY (from_number, to_number)
)
""")


connection.commit()
connection.close()

print("Base de données créée avec succès.")
