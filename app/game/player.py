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

    def take_tokens(self, tokens: dict[GemColor, int]):
        for color, amount in tokens.items():
            self.tokens[color] += amount

    def return_tokens(self, tokens: dict[GemColor, int]):
        for color, amount in tokens.items():
            self.tokens[color] -= amount

    def buy_card(self, card: Card, payment: dict[GemColor, int]):
        for gem_color, amount in payment.items():
            self.tokens[gem_color] -= amount

        self.cards[card.bonus] += 1
        self.points += card.points
        
    def reserve_card(self, card: Card):
        self.reserved_cards.append(card)

    def receive_noble(self, noble: Noble):
        self.nobles.append(noble)