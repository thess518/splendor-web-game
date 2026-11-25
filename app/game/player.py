from dataclasses import dataclass
from app.game.token import GemColor
from app.game.card import Card
from app.game.noble import Noble


@dataclass
class Player:
    player_id: int
    tokens: dict[GemColor, int]
    cards: dict[GemColor, int]
    reserved_cards: list[Card]
    nobles: list[Noble]
    points: int

    @classmethod
    def create_initial_player(cls, player_id: int):
        tokens = {}
        cards = {}
        
        for color in GemColor:
            tokens[color] = 0
            if color != GemColor.GOLD:
                cards[color] = 0

        return cls(
            player_id=player_id,
            tokens=tokens,
            cards=cards,
            reserved_cards=[],
            nobles=[],
            points=0
        )