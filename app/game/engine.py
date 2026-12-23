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
        self.noble_selected_this_turn = False

    def _validate_token_dict(self, tokens: dict[GemColor, int]):
        for color, amount in tokens.items():
            if not isinstance(color, GemColor):
                raise ValueError("Token color must be a GemColor.")
            if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
                raise ValueError("Token amount must be a positive integer.")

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
        self._validate_token_dict(tokens)

        if GemColor.GOLD in tokens:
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

    def can_buy_card(self, card: Card) -> bool:
        player = self.players[self.current_player_index]
        gold_needed = 0

        for color, amount in card.cost.items():
            amount = max(0, amount - player.cards[color])

            if player.tokens[color] < amount:
                gold_needed += amount - player.tokens[color]

        if player.tokens[GemColor.GOLD] < gold_needed:
            return False

        return True

    def calculate_card_payment(self, card: Card, gold_payment: dict[GemColor, int]):
        self._validate_token_dict(gold_payment)
        
        player = self.players[self.current_player_index]
        payment = card.cost.copy()

        for color, amount in payment.items():
            payment[color] = max(0, amount - player.cards[color])

        for color, amount in gold_payment.items():
            if color == GemColor.GOLD:
                raise ValueError("GOLD tokens cannot replace themselves.")
            
            if color not in card.cost:
                raise ValueError("GOLD tokens can only replace the card's required gem colors.")

            if amount > payment[color]:
                raise ValueError("GOLD payment exceeds the required amount.")
                
            payment[color] -= amount

        for color, amount in payment.items():
            if player.tokens[color] < payment[color]:
                raise ValueError("Player does not have enough tokens of this color.")

        if player.tokens[GemColor.GOLD] < sum(amount for amount in gold_payment.values()):
            raise ValueError("Player does not have enough GOLD tokens.")

        payment[GemColor.GOLD] = sum(amount for amount in gold_payment.values())

        return payment

    def buy_card(self, card: Card, payment: dict[GemColor, int]):
        player = self.players[self.current_player_index]
        tier = card.tier

        if card not in self.visible_cards[tier] and card not in player.reserved_cards:
            raise ValueError("Card must be visible or reserved by the current player.")

        player.buy_card(card, payment)

        for color, amount in payment.items():
            self.token_bank.return_tokens(color, amount)

        if card in self.visible_cards[tier]:
            self.visible_cards[tier].remove(card)

            if self.card_deck[tier]:
                self.visible_cards[tier].append(self.card_deck[tier].pop())
        else:
            player.reserved_cards.remove(card)

    def get_eligible_nobles(self) -> list[Noble]:
        player = self.players[self.current_player_index]
        eligible_nobles = []

        for noble in self.available_nobles:
            if all(player.cards[color] >= amount for color, amount in noble.request.items()):
                eligible_nobles.append(noble)

        return eligible_nobles

    def select_noble(self, noble: Noble):
        if self.noble_selected_this_turn:
            raise ValueError("Noble already selected this turn.")

        player = self.players[self.current_player_index]

        if noble not in self.available_nobles:
            raise ValueError("Noble must be one of the available nobles.")

        for color, amount in noble.request.items():
            if player.cards[color] < amount:
                raise ValueError("Player does not meet the noble's requirements.")

        player.nobles.append(noble)
        player.points += 3
        self.available_nobles.remove(noble)
        self.noble_selected_this_turn = True

    def get_exceeded_token_count(self) -> int:
        player = self.players[self.current_player_index]
        tokens = sum(amount for amount in player.tokens.values())

        return max(tokens - 10, 0)
    
    def return_tokens(self, tokens: dict[GemColor, int]):
        self._validate_token_dict(tokens)
                    
        player = self.players[self.current_player_index]
        exceeded_tokens = self.get_exceeded_token_count()

        if sum(amount for amount in tokens.values()) != exceeded_tokens:
            raise ValueError("Returned token count must equal the exceeded token count.")

        for color, amount in tokens.items():
            if player.tokens[color] < amount:
                raise ValueError("Player does not have enough tokens.")

        for color, amount in tokens.items():
            player.tokens[color] -= amount
            self.token_bank.return_tokens(color, amount)

    def next_turn(self):
        if self.current_player_index == len(self.players) - 1:
            self.current_player_index = 0
        else:
            self.current_player_index += 1

        self.noble_selected_this_turn = False

    def reserve_card(self, card: Card):
        player = self.players[self.current_player_index]
        tier = card.tier

        if len(player.reserved_cards) >= 3:
            raise ValueError("Player cannot reserve more than 3 cards.")

        if card in self.visible_cards[tier]:
            self.visible_cards[tier].remove(card)

            if self.card_deck[tier]:
                self.visible_cards[tier].append(self.card_deck[tier].pop())
        elif self.card_deck[tier] and card == self.card_deck[tier][-1]:
            self.card_deck[tier].pop()
        else:
            raise ValueError("Card must be visible or at the top of a deck.")

        player.reserve_card(card)

        if self.token_bank.tokens[GemColor.GOLD] > 0:
            self.token_bank.take_tokens(GemColor.GOLD, 1)
            player.take_tokens({GemColor.GOLD: 1})

    def is_game_over(self) -> bool:
        if self.current_player_index != len(self.players) -1:
            return False
        elif max(player.points for player in self.players) < 15:
            return False
        else:
            return True

    def find_winner(self) -> Player | None:
        if not self.is_game_over():
            raise ValueError("The game has not ended yet.")

        max_points = max(player.points for player in self.players)

        candidates = [
            player for player in self.players
            if player.points == max_points
        ]

        if len(candidates) == 1:
            return candidates[0]
        
        min_cards = min(sum(player.cards.values()) for player in candidates)

        candidates = [
            player for player in candidates
            if sum(player.cards.values()) == min_cards
        ]

        return candidates[0] if len(candidates) == 1 else None