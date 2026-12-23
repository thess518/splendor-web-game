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


@pytest.fixture
def game_with_player_tokens(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    player.take_tokens({GemColor.BLACK: 2})
    return initialized_game


@pytest.fixture
def game_with_player_cards(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    player.cards = {
        GemColor.BLACK: 4,
        GemColor.BLUE: 4,
        GemColor.GREEN: 4,
        GemColor.RED: 4,
        GemColor.WHITE: 4
    }
    return initialized_game


@pytest.fixture
def payment_card():
    return Card(
        card_id=100,
        tier=1,
        bonus=GemColor.GREEN,
        points=1,
        cost={
            GemColor.BLACK: 3,
            GemColor.BLUE: 2
        }
    )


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


def test_can_buy_card_with_regular_tokens(initialized_game, payment_card):
    player = initialized_game.players[0]
    player.tokens[GemColor.BLACK] = 3
    player.tokens[GemColor.BLUE] = 2

    assert initialized_game.can_buy_card(payment_card) is True


def test_cannot_buy_card_with_insufficient_tokens(initialized_game, payment_card):
    player = initialized_game.players[0]
    player.tokens[GemColor.BLACK] = 1
    player.tokens[GemColor.BLUE] = 1

    assert initialized_game.can_buy_card(payment_card) is False


def test_can_buy_card_with_gold_tokens(initialized_game, payment_card):
    player = initialized_game.players[0]
    player.tokens[GemColor.BLACK] = 2
    player.tokens[GemColor.BLUE] = 1
    player.tokens[GemColor.GOLD] = 2

    assert initialized_game.can_buy_card(payment_card) is True


def test_can_buy_card_with_discount(initialized_game, payment_card):
    player = initialized_game.players[0]
    player.cards[GemColor.BLACK] = 1
    player.tokens[GemColor.BLACK] = 1
    player.tokens[GemColor.BLUE] = 2

    assert initialized_game.can_buy_card(payment_card) is False


def test_can_buy_card_when_cost_is_fully_discounted(initialized_game, payment_card):
    player = initialized_game.players[0]
    player.cards[GemColor.BLACK] = 3
    player.cards[GemColor.BLUE] = 2

    assert initialized_game.can_buy_card(payment_card) is True


def test_calculate_card_payment_without_gold(initialized_game, payment_card):
    player = initialized_game.players[0]
    player.cards[GemColor.BLACK] = 1
    player.tokens[GemColor.BLACK] = 2
    player.tokens[GemColor.BLUE] = 2

    payment = initialized_game.calculate_card_payment(payment_card, {})

    assert payment == {
        GemColor.BLACK: 2,
        GemColor.BLUE: 2,
        GemColor.GOLD: 0
    }


def test_calculate_card_payment_with_gold(initialized_game, payment_card):
    player = initialized_game.players[0]
    player.cards[GemColor.BLACK] = 1
    player.tokens[GemColor.BLACK] = 1
    player.tokens[GemColor.BLUE] = 2
    player.tokens[GemColor.GOLD] = 1

    payment = initialized_game.calculate_card_payment(
        payment_card,
        {GemColor.BLACK: 1}
    )

    assert payment == {
        GemColor.BLACK: 1,
        GemColor.BLUE: 2,
        GemColor.GOLD: 1
    }


def test_calculate_card_payment_with_gold_replacing_entire_color(initialized_game, payment_card):
    player = initialized_game.players[0]
    player.tokens[GemColor.BLUE] = 2
    player.tokens[GemColor.GOLD] = 3

    payment = initialized_game.calculate_card_payment(
        payment_card,
        {GemColor.BLACK: 3}
    )

    assert payment == {
        GemColor.BLACK: 0,
        GemColor.BLUE: 2,
        GemColor.GOLD: 3
    }


def test_calculate_card_payment_does_not_modify_card_cost(initialized_game, payment_card):
    original_cost = payment_card.cost.copy()

    player = initialized_game.players[0]
    player.cards[GemColor.BLACK] = 1
    player.tokens[GemColor.BLACK] = 1
    player.tokens[GemColor.BLUE] = 2
    player.tokens[GemColor.GOLD] = 1

    initialized_game.calculate_card_payment(
        payment_card,
        {GemColor.BLACK: 1}
    )

    assert payment_card.cost == original_cost


def test_calculate_card_payment_with_insufficient_gold(initialized_game, payment_card):
    player = initialized_game.players[0]
    player.tokens[GemColor.BLACK] = 3
    player.tokens[GemColor.BLUE] = 2
    player.tokens[GemColor.GOLD] = 0

    with pytest.raises(ValueError):
        initialized_game.calculate_card_payment(
            payment_card,
            {GemColor.BLACK: 1}
        )


def test_calculate_card_payment_with_invalid_color(initialized_game, payment_card):
    with pytest.raises(ValueError):
        initialized_game.calculate_card_payment(
            payment_card,
            {"black": 1}
        )


def test_calculate_card_payment_with_gold_as_payment_color(initialized_game, payment_card):
    with pytest.raises(ValueError):
        initialized_game.calculate_card_payment(
            payment_card,
            {GemColor.GOLD: 1}
        )


@pytest.mark.parametrize("amount", [True, -1, 1.5, "1"])
def test_calculate_card_payment_with_invalid_amount(initialized_game, payment_card, amount):
    with pytest.raises(ValueError):
        initialized_game.calculate_card_payment(
            payment_card,
            {GemColor.BLACK: amount}
        )


def test_calculate_card_payment_with_unrequired_color(initialized_game, payment_card):
    with pytest.raises(ValueError):
        initialized_game.calculate_card_payment(
            payment_card,
            {GemColor.RED: 1}
        )


def test_calculate_card_payment_exceeding_required_amount(initialized_game, payment_card):
    player = initialized_game.players[0]
    player.tokens[GemColor.GOLD] = 3

    with pytest.raises(ValueError):
        initialized_game.calculate_card_payment(
            payment_card,
            {GemColor.BLACK: 4}
        )


def test_calculate_card_payment_with_insufficient_regular_tokens(initialized_game, payment_card):
    player = initialized_game.players[0]
    player.tokens[GemColor.GOLD] = 1

    with pytest.raises(ValueError):
        initialized_game.calculate_card_payment(
            payment_card,
            {GemColor.BLACK: 1}
        )


def test_buy_card(game_with_player_tokens):
    player = game_with_player_tokens.players[game_with_player_tokens.current_player_index]
    card = game_with_player_tokens.visible_cards[1][0]

    game_with_player_tokens.buy_card(card, {GemColor.BLACK: 1})

    assert player.cards[card.bonus] == 1
    assert player.points == card.points


def test_refill_visible_card(game_with_player_tokens):
    card = game_with_player_tokens.visible_cards[1][0]

    game_with_player_tokens.buy_card(card, {GemColor.BLACK: 1})

    assert card not in game_with_player_tokens.visible_cards[card.tier]
    assert len(game_with_player_tokens.visible_cards[card.tier]) == 4


def test_buy_reserved_card(game_with_player_tokens):
    player = game_with_player_tokens.players[game_with_player_tokens.current_player_index]

    player.reserved_cards.append(game_with_player_tokens.card_deck[1].pop())

    card = player.reserved_cards[0]
    visible_cards_before = game_with_player_tokens.visible_cards[card.tier].copy()

    game_with_player_tokens.buy_card(card, {GemColor.BLACK: 1})

    assert card not in game_with_player_tokens.visible_cards[card.tier]
    assert game_with_player_tokens.visible_cards[card.tier] == visible_cards_before
    assert card not in player.reserved_cards
    assert len(player.reserved_cards) == 0


def test_get_eligible_nobles(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]

    noble1 = Noble(0, {GemColor.WHITE: 4, GemColor.BLUE: 4})
    noble2 = Noble(1, {GemColor.BLUE: 4, GemColor.GREEN: 4})
    
    initialized_game.available_nobles = [noble1, noble2]

    player.cards[GemColor.WHITE] = 4
    player.cards[GemColor.BLUE] = 4

    assert noble1 in initialized_game.get_eligible_nobles()
    assert noble2 not in initialized_game.get_eligible_nobles()

    player.cards[GemColor.GREEN] = 4

    assert noble1 in initialized_game.get_eligible_nobles()
    assert noble2 in initialized_game.get_eligible_nobles()


def test_get_eligible_nobles_with_not_enough_cards(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    
    initialized_game.available_nobles = [Noble(0, {GemColor.WHITE: 4, GemColor.BLUE: 4})]

    player.cards[GemColor.WHITE] = 4
    player.cards[GemColor.BLUE] = 3

    assert initialized_game.get_eligible_nobles() == []

    
def test_get_eligible_nobles_with_no_available_nobles(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]

    player.cards[GemColor.WHITE] = 4
    player.cards[GemColor.BLUE] = 4

    initialized_game.available_nobles = []

    assert initialized_game.get_eligible_nobles() == []


def test_noble_adds_points(game_with_player_cards):
    player = game_with_player_cards.players[game_with_player_cards.current_player_index]
    noble = game_with_player_cards.available_nobles[0]

    game_with_player_cards.select_noble(noble)

    assert noble in player.nobles
    assert player.points == 3


def test_select_unavailable_noble(game_with_player_cards):
    invalid_noble = {100: {GemColor.WHITE: 5}}

    with pytest.raises(ValueError):
        game_with_player_cards.select_noble(invalid_noble)


def test_select_noble_without_enough_cards(game_with_player_cards):
    player = game_with_player_cards.players[game_with_player_cards.current_player_index]
    noble = game_with_player_cards.available_nobles[0]

    color = next(iter(noble.request))
    player.cards[color] = noble.request[color] - 1

    with pytest.raises(ValueError):
        game_with_player_cards.select_noble(noble)
    assert player.points == 0
    assert noble not in player.nobles
    assert noble in game_with_player_cards.available_nobles


def test_select_noble_removes_it_from_available_nobles(game_with_player_cards):
    noble = game_with_player_cards.available_nobles[0]

    game_with_player_cards.select_noble(noble)

    assert noble not in game_with_player_cards.available_nobles


def test_player_cannot_select_two_nobles_in_one_turn(game_with_player_cards):
    game_with_player_cards.select_noble(game_with_player_cards.available_nobles[0])

    assert game_with_player_cards.noble_selected_this_turn is True
    assert len(game_with_player_cards.players[game_with_player_cards.current_player_index].nobles) == 1

    with pytest.raises(ValueError):
        game_with_player_cards.select_noble(game_with_player_cards.available_nobles[0])


def test_noble_selection_resets_after_next_turn(game_with_player_cards):
    game_with_player_cards.select_noble(
        game_with_player_cards.available_nobles[0]
    )

    assert game_with_player_cards.noble_selected_this_turn is True

    game_with_player_cards.next_turn()

    assert game_with_player_cards.noble_selected_this_turn is False


def test_get_exceeded_token_count(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    
    player.tokens[GemColor.BLACK] = 4
    player.tokens[GemColor.BLUE] = 4

    assert initialized_game.get_exceeded_token_count() == 0

    player.tokens[GemColor.GREEN] = 4

    assert initialized_game.get_exceeded_token_count() == 2


def test_return_tokens(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]

    player.tokens[GemColor.BLACK] = 4
    player.tokens[GemColor.BLUE] = 4
    player.tokens[GemColor.GREEN] = 4

    initialized_game.return_tokens({GemColor.BLACK: 2})

    assert player.tokens[GemColor.BLACK] == 2
    assert player.tokens[GemColor.BLUE] == 4
    assert player.tokens[GemColor.GREEN] == 4
    assert initialized_game.token_bank.tokens[GemColor.BLACK] == 6


def test_return_tokens_when_not_exceeded(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    
    player.tokens[GemColor.BLACK] = 4

    with pytest.raises(ValueError):
        initialized_game.return_tokens({GemColor.BLACK: 2})


def test_return_more_tokens_than_player_has(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    
    player.tokens[GemColor.BLACK] = 3
    player.tokens[GemColor.BLUE] = 4
    player.tokens[GemColor.GREEN] = 4

    with pytest.raises(ValueError):
        initialized_game.return_tokens({GemColor.BLACK: 4})

    assert player.tokens[GemColor.BLACK] == 3


def test_return_more_tokens_than_exceeded(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]

    player.tokens[GemColor.BLACK] = 4
    player.tokens[GemColor.BLUE] = 4
    player.tokens[GemColor.GREEN] = 3

    with pytest.raises(ValueError):
        initialized_game.return_tokens({GemColor.BLACK: 3})

    assert player.tokens[GemColor.BLACK] == 4


def test_return_less_tokens_than_exceeded_tokens(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    
    player.tokens[GemColor.BLACK] = 4
    player.tokens[GemColor.BLUE] = 4
    player.tokens[GemColor.GREEN] = 4

    with pytest.raises(ValueError):
        initialized_game.return_tokens({GemColor.BLACK: 1})

    assert player.tokens[GemColor.BLACK] == 4


def test_next_turn(initialized_game):
    initialized_game.next_turn()

    assert initialized_game.current_player_index == 1


def test_next_turn_returns_to_first_player(initialized_game):
    initialized_game.current_player_index = len(initialized_game.players) - 1

    initialized_game.next_turn()

    assert initialized_game.current_player_index == 0


def test_reserve_visible_card(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    card = initialized_game.visible_cards[1][0]

    initialized_game.reserve_card(card)

    assert card in player.reserved_cards
    assert card not in initialized_game.visible_cards[1]
    assert len(initialized_game.visible_cards[1]) == 4


def test_reserve_card_at_the_top_of_a_deck(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    card = initialized_game.card_deck[1][-1]

    initialized_game.reserve_card(card)

    assert card in player.reserved_cards
    assert card not in initialized_game.card_deck[1]
    assert player.tokens[GemColor.GOLD] == 1


def test_reserve_invalid_card(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    card = initialized_game.card_deck[1][-1]
    
    initialized_game.card_deck[1].pop()

    with pytest.raises(ValueError):
        initialized_game.reserve_card(card)
    assert card not in player.reserved_cards
    assert player.tokens[GemColor.GOLD] == 0


def test_reserve_card_gives_gold_token(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]

    initialized_game.reserve_card(initialized_game.card_deck[1][-1])

    assert player.tokens[GemColor.GOLD] == 1

    initialized_game.token_bank.tokens[GemColor.GOLD] = 0
    initialized_game.reserve_card(initialized_game.card_deck[1][-1])

    assert player.tokens[GemColor.GOLD] == 1


def test_game_not_over_with_less_than_15_points(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]

    player.points = 14

    assert not initialized_game.is_game_over()


def test_game_not_over_before_last_player_finishes(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]

    player.points = 15

    assert not initialized_game.is_game_over()


def test_is_game_over(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]

    player.points = 15
    initialized_game.current_player_index = len(initialized_game.players) -1

    assert initialized_game.is_game_over()


def test_find_winner(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    
    player.points = 15
    initialized_game.current_player_index = len(initialized_game.players) -1

    assert initialized_game.find_winner() == player


def test_find_winner_with_fewer_development_cards(initialized_game):
    player1 = initialized_game.players[0]
    player2 = initialized_game.players[1]

    player1.points = 15
    player2.points = 15

    player1.cards[GemColor.BLACK] = 1
    player2.cards[GemColor.BLACK] = 0

    initialized_game.current_player_index = len(initialized_game.players) -1

    assert initialized_game.find_winner() == player2


def test_find_winner_returns_none_for_draw(initialized_game):
    player1 = initialized_game.players[initialized_game.current_player_index]
    player2 = initialized_game.players[initialized_game.current_player_index + 1]
    
    player1.points = 15
    player2.points = 15

    initialized_game.current_player_index = len(initialized_game.players) -1

    assert initialized_game.find_winner() is None


def test_find_winner_raises_error_if_game_not_over(initialized_game):
    player = initialized_game.players[initialized_game.current_player_index]
    
    player.points = 15

    with pytest.raises(ValueError):
        initialized_game.find_winner()