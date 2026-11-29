import pytest
from app.game.card_loader import load_cards
from app.game.token import GemColor


@pytest.fixture
def cards():
    return load_cards()


def test_card_ids_in_valid_range(cards):
    for card in cards:
        assert 0 <= card.card_id <= 89


def test_card_ids_are_unique(cards):
    card_ids = [card.card_id for card in cards]

    assert len(card_ids) == len(set(card_ids))


def test_valid_card_tiers(cards):
    for card in cards:
        assert card.tier in [1, 2, 3]


def test_valid_card_bonus(cards):
    for card in cards:
        assert card.bonus in [
            GemColor.WHITE,
            GemColor.BLUE,
            GemColor.GREEN,
            GemColor.RED,
            GemColor.BLACK
        ]


def test_valid_card_costs(cards):
    for card in cards:
        for color, amount in card.cost.items():
            assert color != GemColor.GOLD
            assert amount >= 0