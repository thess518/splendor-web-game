import pytest
from app.game.card_loader import load_cards
from app.game.card import Card


@pytest.fixture
def cards():
    return load_cards()


def test_load_whole_cards(cards):
    assert len(cards) == 90


def test_loaded_card_type(cards):
    for card in cards:
        assert isinstance(card, Card)


def test_number_of_tier_cards(cards):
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

    assert len(tier1) == 40
    assert len(tier2) == 30
    assert len(tier3) == 20