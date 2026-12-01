import pytest
from app.game.noble_loader import load_nobles
from app.game.noble import Noble


@pytest.fixture
def nobles():
    return load_nobles()


def test_load_whole_nobles(nobles):
    assert len(nobles) == 10


def test_loaded_noble_type(nobles):
    for noble in nobles:
        assert isinstance(noble, Noble)