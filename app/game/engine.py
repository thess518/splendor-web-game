import random
from app.game.token import TokenBank, GemColor
from app.game.card import Card
from app.game.noble import Noble
from app.game.player import Player
from app.game.card_loader import load_cards
from app.game.noble_loader import load_nobles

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
        for player_id in range(player_count):
            self.players.append(
                Player.create_initial_player(player_id)
            )

        self.token_bank = TokenBank.create_initial_bank(player_count)

        self.current_player_index = 0

        self.card_deck = {tier: [] for tier in range(1, 4)}
        self.create_card_decks()

        self.visible_cards = {tier: [] for tier in range(1, 4)}
        self.draw_initial_visible_cards()

        self.select_available_nobles()

    def create_card_decks(self):
        cards = load_cards()

        for card in cards:
            self.card_deck[card.tier].append(card)

        for tier in self.card_deck:
            random.shuffle(self.card_deck[tier])

    def draw_initial_visible_cards(self):
        for tier in self.card_deck:
            for _ in range(4):
                self.visible_cards[tier].append(self.card_deck[tier].pop())

    def select_available_nobles(self):
        nobles = load_nobles()
        number_of_nobles = len(self.players) + 1
        
        self.available_nobles = random.sample(nobles, number_of_nobles)

    def take_tokens(self, tokens: dict[GemColor, int]):
        for color, amount in tokens.items():
            if not isinstance(color, GemColor):
                raise ValueError("Token color must be a GemColor.")
            if not isinstance(amount, int):
                raise ValueError("Token amount must be an integer.")
            if color == GemColor.GOLD:
                raise ValueError("Players cannot take GOLD tokens directly.")

        if len(tokens) == 3:
            if not all(amount == 1 for amount in tokens.values()):
                raise ValueError("Player must take one token for each different gem color.")
            
            for color in tokens.keys():
                if self.token_bank.tokens[color] < 1:
                    raise ValueError("Not enough tokens in the token bank.")
        elif len(tokens) == 1:
            color = next(iter(tokens))

            if sum(tokens.values()) != 2:
                raise ValueError("Player must take two tokens for same gem color.")
            
            if self.token_bank.tokens[color] < 4:
                raise ValueError("Not enough token in the token bank.")
        else:
            raise ValueError("Player must take either 2 or 3 tokens.")

        for color, amount in tokens.items():
            self.token_bank.take_tokens(color, amount)
        
        self.players[self.current_player_index].take_tokens(tokens)