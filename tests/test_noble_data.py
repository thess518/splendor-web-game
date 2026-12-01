import pytest
from app.game.noble_loader import load_nobles
from app.game.token import GemColor


@pytest.fixture
def nobles():
    return load_nobles()


def test_noble_ids_in_valid_range(nobles):
    for noble in nobles:
        assert 0 <= noble.noble_id <= 9


def test_noble_ids_are_unique(nobles):
    noble_ids = [noble.noble_id for noble in nobles]

    assert len(noble_ids) == len(set(noble_ids))


def test_valid_noble_requests(nobles):
    for noble in nobles:
        for color, amount in noble.request.items():
            assert color != GemColor.GOLD
            assert amount > 0