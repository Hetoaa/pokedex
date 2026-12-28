from clients.pokeapi import get_item_from_api, get_item_category_from_api
from repositories.ball_repository import save_ball, get_all_balls
from schemas.ball import Ball
from services.pokemon_service import get_name_fr, get_number_url


def is_first_generation(item):
    for index in item["game_indices"]:
        if index["generation"]["name"] == "generation-i":
            return True
    return False


def get_prices(item):
    for price in item["prices"]:
        if price["version_group"]["name"] == "red-blue":
            return price["purchase_price"] or 0, price["sell_price"] or 0
    return 0, 0


def scan_balls(connexion):
    poke_ball = get_item_from_api("poke-ball")
    category_id = get_number_url(poke_ball["category"]["url"])
    category = get_item_category_from_api(category_id)

    balls = []
    for item in category["items"]:
        data = get_item_from_api(item["name"])
        if is_first_generation(data):
            purchase_price, sell_price = get_prices(data)
            balls.append(Ball(
                id=data["id"],
                name=data["name"],
                name_fr=get_name_fr(data["names"], data["name"]),
                purchase_price=purchase_price,
                sell_price=sell_price,
            ))

    for ball in balls:
        save_ball(connexion, ball.model_dump())
    return get_all_balls(connexion)
