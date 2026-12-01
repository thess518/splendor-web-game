import json
from pathlib import Path
from app.game.noble import Noble
from app.game.token import GemColor


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "nobles.json"


def load_nobles() -> list[Noble]:
    nobles = []

    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    for noble_data in data:
        nobles.append(Noble(
            noble_data["noble_id"],
            {
                GemColor(color): amount
                for color, amount in noble_data["request"].items()
            }
        ))

    return nobles