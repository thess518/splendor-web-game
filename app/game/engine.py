import random
from app.game.token import TokenBank, GemColor
from app.game.card import Card
from app.game.noble import Noble
from app.game.player import Player
from app.game.card_loader import load_cards

class GameEngine:
    def __init__(self):
        self.players = []
        self.token_bank = None
        self.current_player_index = 0
        self.card_deck = {}
        self.visible_cards = {}
        self.available_nobles = []

    def create_game(self, player_count: int):
        if player_count not in [2, 3, 4]:
            raise ValueError("Player count must be between 2 and 4.")

        self.players = []
        self.token_bank = TokenBank.create_initial_bank(player_count)
        self.current_player_index = 0

        for player_id in range(player_count):
            self.players.append(
                Player.create_initial_player(player_id)
            )

    def create_card_decks(self):
        cards = load_cards()

        tier1 = []
        tier2 = []
        tier3 = []
    
        for card in cards:
            if card.tier == 1:
                tier1.append(card)
            elif card.tier == 2:
                tier2.append(card)
            elif card.tier == 3:
                tier3.append(card)

        random.shuffle(tier1)
        random.shuffle(tier2)
        random.shuffle(tier3)

        self.card_deck = {
            1: tier1,
            2: tier2,
            3: tier3,
        }