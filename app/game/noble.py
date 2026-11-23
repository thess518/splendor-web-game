from dataclasses import dataclass
from app.game.token import GemColor


@dataclass
class Noble:
    noble_id: int
    request: dict[GemColor, int]

    def __post_init__(self):
        if self.noble_id < 0:
            raise ValueError("Noble Id must be non-negative.")

        if not isinstance(self.request, dict):
            raise ValueError("Noble request must be a dictionary.")

        if not self.request:
             raise ValueError("Noble request cannot be empty")

        for gem_color in self.request:
            if gem_color == GemColor.GOLD:
                raise ValueError("Reqested gem color cannot be GOLD.")
            
            if not isinstance(gem_color, GemColor):
                raise ValueError("Gem color of the request must be a GemColor.")

        for card_amount in self.request.values():
            if card_amount <= 0:
                raise ValueError("The number of requested card must be positive.")