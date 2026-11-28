import pytest
from app.game.token import GemColor
from app.game.player import Player
from app.game.card import Card
from app.game.noble import Noble


@pytest.fixture
def sample_player():
    return Player.create_initial_player(0)


@pytest.fixture
def sample_card():
    return Card(0, 1, GemColor.WHITE, 1, {GemColor.BLACK: 4})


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


def test_buy_a_card(sample_player, sample_card):
    sample_player.tokens[GemColor.BLACK] = 3
    sample_player.buy_card(sample_card, {GemColor.BLACK: 2})

    assert sample_player.tokens[GemColor.BLACK] == 1
    assert sample_player.cards[sample_card.bonus] == 1
    assert sample_card.points == sample_card.points


def test_reserve_a_card(sample_player, sample_card):
    sample_player.reserve_card(sample_card)

    assert sample_player.reserved_cards[0] == sample_card


def test_choose_a_noble(sample_player):
    noble = Noble(0, {GemColor.BLACK: 3})

    sample_player.receive_noble(noble)

    assert noble in sample_player.nobles
    assert len(sample_player.nobles) == 1


def test_choose_multiple_nobles(sample_player):
    sample_player.receive_noble(Noble(0, {GemColor.BLACK: 3}))
    sample_player.receive_noble(Noble(1, {GemColor.BLUE: 3}))

    assert len(sample_player.nobles) == 2