import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "pokedex.db"

def get_connection():
    connexion = sqlite3.connect(DB_PATH)
    connexion.row_factory = sqlite3.Row
    try:
        yield connexion
        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
    finally:
        connexion.close()
