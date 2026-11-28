import pytest
from app.game.token import TokenBank, GemColor
from app.game.card import Card
from app.game.noble import Noble
from app.game.player import Player
from app.game.engine import GameEngine


@pytest.fixture
def sample_game():
    return(GameEngine())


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