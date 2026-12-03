import pytest
from app.game.token import TokenBank, GemColor
from app.game.card import Card
from app.game.noble import Noble
from app.game.player import Player
from app.game.engine import GameEngine


@pytest.fixture
def sample_game():
    return(GameEngine())


@pytest.fixture
def game_with_card_decks(sample_game):
    sample_game.card_deck = {tier: [] for tier in range(1, 4)}
    sample_game.create_card_decks()
    return(sample_game)


@pytest.fixture
def initialized_game(sample_game):
    sample_game.create_game(2)
    return sample_game


def test_create_two_players(sample_game):
    sample_game.create_game(2)

    assert len(sample_game.players) == 2
    assert sample_game.players[0].player_id == 0
    assert sample_game.players[1].player_id == 1


def test_create_three_players(sample_game):
    sample_game.create_game(3)

    assert len(sample_game.players) == 3
    assert sample_game.players[0].player_id == 0
    assert sample_game.players[1].player_id == 1
    assert sample_game.players[2].player_id == 2


def test_create_four_players(sample_game):
    sample_game.create_game(4)

    assert len(sample_game.players) == 4
    assert sample_game.players[0].player_id == 0
    assert sample_game.players[1].player_id == 1
    assert sample_game.players[2].player_id == 2
    assert sample_game.players[3].player_id == 3


def test_invalid_player_count(sample_game):
    with pytest.raises(ValueError):
        sample_game.create_game(1)

    with pytest.raises(ValueError):
        sample_game.create_game(5)


def test_initialize_token_bank(sample_game):
    for player_count in range(2, 5):
        sample_game.create_game(player_count)

        if player_count in [2, 3]:
            assert sample_game.token_bank.tokens[GemColor.BLACK] == player_count + 2
        else:
            assert sample_game.token_bank.tokens[GemColor.BLACK] == 7

        assert sample_game.token_bank.tokens[GemColor.GOLD] == 5


def test_initialize_current_player(sample_game):
    sample_game.create_game(2)

    assert sample_game.current_player_index == 0


def test_games_have_independent_players():
    game1 = GameEngine()
    game2 = GameEngine()

    game1.create_game(2)
    game2.create_game(2)

    game1.players[0].tokens[GemColor.WHITE] = 3

    assert game2.players[0].tokens[GemColor.WHITE] == 0


def test_card_deck_counts(game_with_card_decks):
    assert len(game_with_card_decks.card_deck[1]) == 40
    assert len(game_with_card_decks.card_deck[2]) == 30
    assert len(game_with_card_decks.card_deck[3]) == 20


def test_cards_are_in_correct_tier(game_with_card_decks):
    for tier, cards in game_with_card_decks.card_deck.items():
        for card in cards:
            assert card.tier == tier


def test_all_cards_are_unique(game_with_card_decks):
    all_cards = (
        game_with_card_decks.card_deck[1]
        + game_with_card_decks.card_deck[2]
        + game_with_card_decks.card_deck[3]
    )

    card_ids = [card.card_id for card in all_cards]

    assert len(card_ids) == 90
    assert len(set(card_ids)) == 90


def test_initial_visible_cards_have_four_cards(initialized_game):
    for tier in initialized_game.visible_cards:
        assert len(initialized_game.visible_cards[tier]) == 4


def test_card_deck_counts_after_initial_draw(initialized_game):
    assert len(initialized_game.card_deck[1]) == 36
    assert len(initialized_game.card_deck[2]) == 26
    assert len(initialized_game.card_deck[3]) == 16


def test_visible_cards_are_not_in_card_deck(initialized_game):
    for tier in initialized_game.card_deck:
        for card in initialized_game.visible_cards[tier]:
            assert card not in initialized_game.card_deck[tier]


def test_selected_noble_counts(sample_game):
    for player in range(2, 5):
        sample_game.create_game(player)
        assert len(sample_game.available_nobles) == player + 1


def test_selected_nobles_are_unique(sample_game):
    sample_game.create_game(4)

    noble_ids = [
        noble.noble_id
        for noble in sample_game.available_nobles
    ]

    assert len(noble_ids) == len(set(noble_ids))


def test_take_three_different_tokens(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]

    initialized_game.take_tokens({
        GemColor.BLACK: 1,
        GemColor.BLUE: 1,
        GemColor.GREEN:1
    })

    for color, amount in initialized_game.token_bank.tokens.items():
        if color in [GemColor.BLACK, GemColor.BLUE, GemColor.GREEN]:
            assert amount == 3
        elif color == GemColor.GOLD:
            assert amount == 5
        else:
            assert amount == 4

    for color, amount in player.tokens.items():
        if color in [GemColor.BLACK, GemColor.BLUE, GemColor.GREEN]:
            assert amount == 1
        else:
            assert amount == 0


def test_take_two_same_tokens(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]

    initialized_game.take_tokens({
        GemColor.BLACK: 2
    })

    for color, amount in initialized_game.token_bank.tokens.items():
        if color == GemColor.BLACK:
            assert amount == 2
        elif color == GemColor.GOLD:
            assert amount == 5
        else:
            assert amount == 4

    for color, amount in player.tokens.items():
        if color == GemColor.BLACK:
            assert amount == 2
        else:
            assert amount == 0


def test_take_gold_token(initialized_game):
    with pytest.raises(ValueError):
        initialized_game.take_tokens({
            GemColor.GOLD: 1
        })


def test_take_two_different_tokens(initialized_game):
    with pytest.raises(ValueError):
        initialized_game.take_tokens({
            GemColor.BLACK: 1,
            GemColor.BLUE: 1
        })


def test_take_zero_token(initialized_game):
    with pytest.raises(ValueError):
        initialized_game.take_tokens({
            GemColor.BLACK: 1,
            GemColor.BLUE: 1,
            GemColor.WHITE: 0
        })


def test_take_three_different_tokens_with_invalid_amount(initialized_game):
    with pytest.raises(ValueError):
        initialized_game.take_tokens({
            GemColor.BLACK: 1,
            GemColor.BLUE: 1,
            GemColor.WHITE: 2
        })


def test_take_three_different_tokens_from_not_enough_tokens(initialized_game):
    initialized_game.token_bank.tokens[GemColor.BLACK] = 0
    
    with pytest.raises(ValueError):
        initialized_game.take_tokens({
            GemColor.BLACK: 1,
            GemColor.BLUE: 1,
            GemColor.WHITE: 1
        })        


def test_take_two_same_tokens_from_not_enough_tokens(initialized_game):
    initialized_game.token_bank.tokens[GemColor.BLACK] = 3
    
    with pytest.raises(ValueError):
        initialized_game.take_tokens({
            GemColor.BLACK: 2
        })


def test_invalid_take_tokens_does_not_change_token_bank(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    
    with pytest.raises(ValueError):
        initialized_game.take_tokens({
            GemColor.BLACK: 3
        })

    assert initialized_game.token_bank.tokens[GemColor.BLACK] == 4
    assert player.tokens[GemColor.BLACK] == 0