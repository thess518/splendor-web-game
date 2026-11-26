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


def test_take_a_white_token(sample_player):
    sample_player.take_tokens({GemColor.WHITE: 1})

    assert sample_player.tokens[GemColor.WHITE] == 1


def test_take_two_white_token(sample_player):
    sample_player.take_tokens({GemColor.WHITE: 2})
    
    assert sample_player.tokens[GemColor.WHITE] == 2


def test_take_various_tokens(sample_player):
    sample_player.take_tokens({
        GemColor.WHITE: 1,
        GemColor.BLACK: 1,
        GemColor.BLUE: 1
    })

    assert sample_player.tokens[GemColor.WHITE] == 1
    assert sample_player.tokens[GemColor.BLACK] == 1
    assert sample_player.tokens[GemColor.BLUE] == 1


def test_take_zero_token(sample_player):
    with pytest.raises(ValueError):
        sample_player.take_tokens({GemColor.WHITE: 0})


def test_take_negative_tokens(sample_player):
    with pytest.raises(ValueError):
        sample_player.take_tokens({GemColor.WHITE: -1})


def test_take_string_amount_of_token(sample_player):
    with pytest.raises(ValueError):
        sample_player.take_tokens({GemColor.WHITE: "1"})


def test_take_string_token(sample_player):
    with pytest.raises(ValueError):
        sample_player.take_tokens({"white": 1})


def test_invalid_take_does_not_change_player_tokens(sample_player):
    with pytest.raises(ValueError):
        sample_player.take_tokens({GemColor.WHITE: -1})

    assert sample_player.tokens[GemColor.WHITE] == 0


def test_return_white_token(sample_player):
    sample_player.take_tokens({GemColor.WHITE: 2})

    sample_player.return_tokens({GemColor.WHITE: 1})

    assert sample_player.tokens[GemColor.WHITE] == 1


def test_return_various_tokens(sample_player):
    sample_player.take_tokens({
        GemColor.WHITE: 1,
        GemColor.BLACK: 1,
        GemColor.BLUE: 1
    })

    sample_player.return_tokens({
        GemColor.WHITE: 1,
        GemColor.BLACK: 1
    })

    assert sample_player.tokens[GemColor.WHITE] == 0
    assert sample_player.tokens[GemColor.BLACK] == 0
    assert sample_player.tokens[GemColor.BLUE] == 1


def test_return_zero_token(sample_player):
    with pytest.raises(ValueError):
        sample_player.return_tokens({GemColor.WHITE: 0})


def test_return_negative_tokens(sample_player):
    with pytest.raises(ValueError):
        sample_player.return_tokens({GemColor.WHITE: -1})


def test_return_string_amount_of_token(sample_player):
    with pytest.raises(ValueError):
        sample_player.return_tokens({GemColor.WHITE: "1"})


def test_return_string_token(sample_player):
    with pytest.raises(ValueError):
        sample_player.return_tokens({"white": 1})


def test_return_more_tokens_than_owned(sample_player):
    sample_player.take_tokens({GemColor.WHITE: 1})

    with pytest.raises(ValueError):
        sample_player.return_tokens({GemColor.WHITE: 2})

    assert sample_player.tokens[GemColor.WHITE] == 1


def test_invalid_return_does_not_change_player_tokens(sample_player):
    sample_player.take_tokens({
        GemColor.WHITE: 2,
        GemColor.BLUE: 1
    })

    with pytest.raises(ValueError):
        sample_player.return_tokens({
            GemColor.WHITE: 1,
            GemColor.BLUE: 2
            })

    assert sample_player.tokens[GemColor.WHITE] == 2
    assert sample_player.tokens[GemColor.BLUE] == 1