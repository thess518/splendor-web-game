import pytest
from app.game.token import GemColor
from app.game.noble import Noble


@pytest.fixture
def sample_noble():
    return Noble(
        0,
        {
            GemColor.WHITE: 3,
            GemColor.BLACK: 3,
            GemColor.RED: 3
        }
    )


def test_initial_noble_id(sample_noble):
    assert sample_noble.noble_id == 0


def test_initial_invalid_noble_id():
    with pytest.raises(ValueError):
        Noble(
            -1,
            {
                GemColor.WHITE: 3
            }
        )


def test_initial_requested_white_cards(sample_noble):
    assert sample_noble.request[GemColor.WHITE] == 3


def test_initial_requested_black_cards(sample_noble):
    assert sample_noble.request[GemColor.BLACK] == 3


def test_initial_requested_red_cards(sample_noble):
    assert sample_noble.request[GemColor.RED] == 3


def test_initial_noble_with_gold_request():
    with pytest.raises(ValueError):
        Noble(
            0,
            {
                GemColor.GOLD: 3
            }
        )


def test_initial_noble_with_string_request_key():
    with pytest.raises(ValueError):
        Noble(
            0,
            {
                "white": 3
            }
        )


def test_initial_noble_with_string_request():
    with pytest.raises(ValueError):
        Noble(
            0,
            "white"
        )    


def test_initial_noble_with_zero_request():
    with pytest.raises(ValueError):
        Noble(
            0,
            {
                GemColor.WHITE: 0
            }
        )


def test_initial_noble_with_negative_number_of_request():
    with pytest.raises(ValueError):
        Noble(
            0,
            {
                GemColor.WHITE: -1
            }
        )


def test_initial_noble_with_empty_request():
    with pytest.raises(ValueError):
        Noble(
            0,
            {}
        )