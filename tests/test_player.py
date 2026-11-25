import pytest
from app.game.token import GemColor
from app.game.player import Player


@pytest.fixture
def sample_player():
    return Player.create_initial_player(0)


def test_initial_player_token_colors(sample_player):
    assert set(sample_player.tokens.keys()) == set(GemColor)


def test_initial_player_token_amount(sample_player):
    for amount in sample_player.tokens.values():
        assert amount == 0


def test_initial_player_card_colors(sample_player):
    expected_colors = set(GemColor) - {GemColor.GOLD}
    assert set(sample_player.cards.keys()) == expected_colors


def test_initial_player_card_amount(sample_player):
    for amount in sample_player.cards.values():
        assert amount == 0


def test_players_have_independent_tokens():
    player1 = Player.create_initial_player(0)
    player2 = Player.create_initial_player(1)

    player1.tokens[GemColor.WHITE] = 3

    assert player2.tokens[GemColor.WHITE] == 0


def test_players_have_independent_cards():
    player1 = Player.create_initial_player(0)
    player2 = Player.create_initial_player(1)

    player1.cards[GemColor.BLUE] = 2

    assert player2.cards[GemColor.BLUE] == 0