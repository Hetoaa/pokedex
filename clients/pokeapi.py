import requests

BASE_URL = "https://pokeapi.co/api/v2"
TIMEOUT = 10


def call_api(path):
    response = requests.get(f"{BASE_URL}/{path}", timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def get_pokemon_from_api(number):
    return call_api(f"pokemon/{number}")


def get_species_from_api(number):
    return call_api(f"pokemon-species/{number}")


def get_type_from_api(type_name):
    return call_api(f"type/{type_name}")


def get_evolution_chain_from_api(chain_id):
    return call_api(f"evolution-chain/{chain_id}")
