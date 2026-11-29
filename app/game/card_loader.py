import json
from pathlib import Path
from app.game.card import Card
from app.game.token import GemColor


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "cards.json"


def load_cards() -> list[Card]:
    cards = []

    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    for card_data in data:
        cards.append(Card(
            card_data["card_id"],
            card_data["tier"],
            GemColor(card_data["bonus"]),
            card_data["points"],
            {
                GemColor(color): amount
                for color, amount in card_data["cost"].items()
            }
        ))

    return cards