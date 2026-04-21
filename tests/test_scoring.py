import pytest

from canasta import Card, HandResult, InvalidMeldError, Meld, Rank, Suit, score_hand


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def natural(rank: Rank, count: int, suit: Suit = Suit.SPADES) -> list[Card]:
    return [Card(rank, suit) for _ in range(count)]


def wilds(jokers: int = 0, twos: int = 0) -> list[Card]:
    cards = [Card(Rank.JOKER) for _ in range(jokers)]
    cards += [Card(Rank.TWO, Suit.SPADES) for _ in range(twos)]
    return cards


def red_three(count: int = 1) -> list[Card]:
    return [Card(Rank.THREE, Suit.HEARTS) for _ in range(count)]


# ---------------------------------------------------------------------------
# Card
# ---------------------------------------------------------------------------

class TestCard:
    def test_joker_is_wild(self):
        assert Card(Rank.JOKER).is_wild()

    def test_two_is_wild(self):
        assert Card(Rank.TWO, Suit.CLUBS).is_wild()

    def test_king_is_not_wild(self):
        assert not Card(Rank.KING, Suit.SPADES).is_wild()

    def test_red_three_detection(self):
        assert Card(Rank.THREE, Suit.HEARTS).is_red_three()
        assert Card(Rank.THREE, Suit.DIAMONDS).is_red_three()
        assert not Card(Rank.THREE, Suit.CLUBS).is_red_three()
        assert not Card(Rank.THREE, Suit.SPADES).is_red_three()

    def test_black_three_detection(self):
        assert Card(Rank.THREE, Suit.CLUBS).is_black_three()
        assert Card(Rank.THREE, Suit.SPADES).is_black_three()
        assert not Card(Rank.THREE, Suit.HEARTS).is_black_three()

    @pytest.mark.parametrize("rank,expected", [
        (Rank.JOKER, 50),
        (Rank.ACE, 20),
        (Rank.TWO, 20),
        (Rank.KING, 10),
        (Rank.SEVEN, 5),
        (Rank.THREE, 5),
    ])
    def test_point_values(self, rank, expected):
        suit = None if rank == Rank.JOKER else Suit.SPADES
        assert Card(rank, suit).point_value() == expected


# ---------------------------------------------------------------------------
# Meld validation
# ---------------------------------------------------------------------------

class TestMeldValidation:
    def test_valid_meld(self):
        meld = Meld(Rank.KING, natural_cards=natural(Rank.KING, 3))
        assert meld.total_cards == 3

    def test_requires_at_least_two_natural_cards(self):
        with pytest.raises(InvalidMeldError, match="at least 2 natural"):
            Meld(Rank.KING, natural_cards=natural(Rank.KING, 1), wild_cards=wilds(twos=2))

    def test_requires_at_least_three_total_cards(self):
        with pytest.raises(InvalidMeldError, match="at least 3 cards"):
            Meld(Rank.KING, natural_cards=natural(Rank.KING, 2))

    def test_wilds_may_not_outnumber_naturals(self):
        with pytest.raises(InvalidMeldError, match="Wild cards may not outnumber"):
            Meld(Rank.KING, natural_cards=natural(Rank.KING, 2), wild_cards=wilds(jokers=3))

    def test_cannot_meld_threes(self):
        with pytest.raises(InvalidMeldError, match="Cannot meld"):
            Meld(Rank.THREE, natural_cards=natural(Rank.THREE, 3))

    def test_cannot_meld_jokers(self):
        with pytest.raises(InvalidMeldError, match="Cannot meld"):
            Meld(Rank.JOKER, natural_cards=[])

    def test_mismatched_natural_card_rank(self):
        with pytest.raises(InvalidMeldError, match="does not match meld rank"):
            Meld(Rank.KING, natural_cards=[Card(Rank.QUEEN, Suit.SPADES)] * 3)

    def test_wild_card_in_natural_list_rejected(self):
        with pytest.raises(InvalidMeldError, match="Wild card placed in natural_cards"):
            Meld(Rank.KING, natural_cards=[Card(Rank.JOKER)] * 3)


# ---------------------------------------------------------------------------
# Canasta detection
# ---------------------------------------------------------------------------

class TestCanastaDetection:
    def test_no_canasta_below_seven(self):
        meld = Meld(Rank.KING, natural_cards=natural(Rank.KING, 6))
        assert not meld.is_canasta

    def test_natural_canasta(self):
        meld = Meld(Rank.KING, natural_cards=natural(Rank.KING, 7))
        assert meld.is_canasta
        assert meld.is_natural_canasta
        assert not meld.is_mixed_canasta
        assert meld.canasta_bonus() == 500

    def test_mixed_canasta(self):
        meld = Meld(Rank.KING, natural_cards=natural(Rank.KING, 5), wild_cards=wilds(twos=2))
        assert meld.is_canasta
        assert meld.is_mixed_canasta
        assert not meld.is_natural_canasta
        assert meld.canasta_bonus() == 300

    def test_canasta_with_eight_cards(self):
        meld = Meld(Rank.QUEEN, natural_cards=natural(Rank.QUEEN, 8))
        assert meld.is_natural_canasta
        assert meld.canasta_bonus() == 500

    def test_no_bonus_for_incomplete_meld(self):
        meld = Meld(Rank.ACE, natural_cards=natural(Rank.ACE, 4))
        assert meld.canasta_bonus() == 0


# ---------------------------------------------------------------------------
# Meld card points
# ---------------------------------------------------------------------------

class TestMeldCardPoints:
    def test_all_kings(self):
        meld = Meld(Rank.KING, natural_cards=natural(Rank.KING, 3))
        assert meld.card_points() == 30  # 3 × 10

    def test_naturals_and_wilds(self):
        meld = Meld(
            Rank.SEVEN,
            natural_cards=natural(Rank.SEVEN, 3),
            wild_cards=wilds(jokers=1, twos=1),
        )
        # 3×5 (sevens) + 50 (joker) + 20 (two) = 85
        assert meld.card_points() == 85

    def test_total_meld_points_includes_bonus(self):
        meld = Meld(Rank.ACE, natural_cards=natural(Rank.ACE, 7))
        # 7×20 (aces) + 500 (natural canasta) = 640
        assert meld.total_meld_points() == 640


# ---------------------------------------------------------------------------
# score_hand
# ---------------------------------------------------------------------------

class TestScoreHand:
    def test_empty_hand_no_play(self):
        result = score_hand(melds=[], hand_cards=[], red_threes=[])
        assert result.total == 0

    def test_single_non_canasta_meld(self):
        meld = Meld(Rank.KING, natural_cards=natural(Rank.KING, 3))
        result = score_hand(melds=[meld], hand_cards=[], red_threes=[])
        assert result.meld_card_points == 30
        assert result.canasta_bonuses == 0
        assert result.total == 30

    def test_natural_canasta_bonus(self):
        meld = Meld(Rank.QUEEN, natural_cards=natural(Rank.QUEEN, 7))
        result = score_hand(melds=[meld], hand_cards=[], red_threes=[])
        # 7×10 + 500 = 570
        assert result.canasta_bonuses == 500
        assert result.meld_card_points == 70
        assert result.total == 570

    def test_mixed_canasta_bonus(self):
        meld = Meld(
            Rank.NINE,
            natural_cards=natural(Rank.NINE, 5),
            wild_cards=wilds(jokers=1, twos=1),
        )
        result = score_hand(melds=[meld], hand_cards=[], red_threes=[])
        # 5×10 + 50 + 20 + 300 = 420
        assert result.canasta_bonuses == 300
        assert result.total == 420

    def test_multiple_canastas(self):
        natural_c = Meld(Rank.KING, natural_cards=natural(Rank.KING, 7))
        mixed_c = Meld(
            Rank.FIVE,
            natural_cards=natural(Rank.FIVE, 5),
            wild_cards=wilds(twos=2),
        )
        result = score_hand(melds=[natural_c, mixed_c], hand_cards=[], red_threes=[])
        assert result.canasta_bonuses == 800  # 500 + 300
        # kings: 7×10=70, fives: 5×5=25, twos: 2×20=40
        assert result.meld_card_points == 135

    def test_hand_penalty(self):
        hand = [Card(Rank.KING, Suit.HEARTS), Card(Rank.SEVEN, Suit.CLUBS)]
        result = score_hand(melds=[], hand_cards=hand, red_threes=[])
        assert result.hand_penalty == -15  # 10 + 5
        assert result.total == -15

    def test_joker_in_hand_penalty(self):
        hand = [Card(Rank.JOKER)]
        result = score_hand(melds=[], hand_cards=hand, red_threes=[])
        assert result.hand_penalty == -50

    def test_going_out_bonus(self):
        meld = Meld(Rank.KING, natural_cards=natural(Rank.KING, 3))
        result = score_hand(melds=[meld], hand_cards=[], red_threes=[], went_out=True)
        assert result.going_out_bonus == 100
        assert result.total == 30 + 100

    def test_going_out_concealed_bonus(self):
        meld = Meld(Rank.KING, natural_cards=natural(Rank.KING, 3))
        result = score_hand(
            melds=[meld], hand_cards=[], red_threes=[], went_out_concealed=True
        )
        assert result.going_out_bonus == 200
        assert result.total == 30 + 200

    def test_concealed_implies_went_out(self):
        # went_out_concealed=True should work even without went_out=True
        meld = Meld(Rank.ACE, natural_cards=natural(Rank.ACE, 3))
        result = score_hand(melds=[meld], hand_cards=[], red_threes=[], went_out_concealed=True)
        assert result.going_out_bonus == 200

    def test_red_threes_positive_with_meld(self):
        meld = Meld(Rank.KING, natural_cards=natural(Rank.KING, 3))
        result = score_hand(melds=[meld], hand_cards=[], red_threes=red_three(2))
        assert result.red_three_points == 200

    def test_red_threes_negative_without_meld(self):
        result = score_hand(melds=[], hand_cards=[], red_threes=red_three(2))
        assert result.red_three_points == -200
        assert result.total == -200

    def test_all_four_red_threes_worth_800(self):
        meld = Meld(Rank.KING, natural_cards=natural(Rank.KING, 3))
        result = score_hand(melds=[meld], hand_cards=[], red_threes=red_three(4))
        assert result.red_three_points == 800

    def test_all_four_red_threes_negative_without_meld(self):
        result = score_hand(melds=[], hand_cards=[], red_threes=red_three(4))
        assert result.red_three_points == -800

    def test_red_three_in_hand_not_double_penalised(self):
        # A red three accidentally left in hand_cards should not generate a penalty
        hand = [Card(Rank.THREE, Suit.HEARTS)]
        result = score_hand(melds=[], hand_cards=hand, red_threes=[])
        assert result.hand_penalty == 0

    def test_comprehensive_hand(self):
        """
        Natural canasta of aces + mixed canasta of kings + 2 red threes +
        3 unmelded cards + going-out bonus.

        Aces (natural canasta): 7 × 20 = 140 pts + 500 bonus = 640
        Kings (mixed canasta):  5 × 10 = 50 + joker 50 + two 20 = 120 pts + 300 bonus = 420
        Red threes (×2):        200 pts
        Going out:              100 pts
        Hand penalty:           -(10 + 10 + 5) = -25 (queen + jack + seven)
        Total:                  640 + 420 + 200 + 100 - 25 = 1335
        """
        ace_canasta = Meld(Rank.ACE, natural_cards=natural(Rank.ACE, 7))
        king_canasta = Meld(
            Rank.KING,
            natural_cards=natural(Rank.KING, 5),
            wild_cards=[Card(Rank.JOKER), Card(Rank.TWO, Suit.HEARTS)],
        )
        hand = [
            Card(Rank.QUEEN, Suit.SPADES),
            Card(Rank.JACK, Suit.CLUBS),
            Card(Rank.SEVEN, Suit.DIAMONDS),
        ]
        result = score_hand(
            melds=[ace_canasta, king_canasta],
            hand_cards=hand,
            red_threes=red_three(2),
            went_out=True,
        )
        assert result.meld_card_points == 260   # 140 + 120
        assert result.canasta_bonuses == 800    # 500 + 300
        assert result.red_three_points == 200
        assert result.going_out_bonus == 100
        assert result.hand_penalty == -25
        assert result.total == 1335
