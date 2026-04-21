"""
Canasta hand scoring.

Score breakdown:
  + Card point values for all melded cards
  + Canasta bonuses: 500 per natural canasta, 300 per mixed canasta
  + Red three bonuses: 100 each (800 for all four); negative when team has no meld
  + Going-out bonus: 200 concealed, 100 otherwise
  - Card point values for cards remaining in hand
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List

from .card import Card
from .meld import Meld

GOING_OUT_BONUS = 100
GOING_OUT_CONCEALED_BONUS = 200
RED_THREE_VALUE = 100
ALL_RED_THREES_VALUE = 800
RED_THREE_COUNT = 4


@dataclass
class HandResult:
    """Itemised score for one hand."""

    meld_card_points: int
    canasta_bonuses: int
    red_three_points: int  # negative when team has no completed meld
    going_out_bonus: int
    hand_penalty: int  # always <= 0
    total: int

    def __str__(self) -> str:
        lines = [
            f"  Meld card points  : {self.meld_card_points:+d}",
            f"  Canasta bonuses   : {self.canasta_bonuses:+d}",
            f"  Red three points  : {self.red_three_points:+d}",
            f"  Going-out bonus   : {self.going_out_bonus:+d}",
            f"  Hand penalty      : {self.hand_penalty:+d}",
            f"  ─────────────────────────────",
            f"  Total             : {self.total:+d}",
        ]
        return "\n".join(lines)


def score_hand(
    melds: List[Meld],
    hand_cards: List[Card],
    red_threes: List[Card],
    went_out: bool = False,
    went_out_concealed: bool = False,
) -> HandResult:
    """
    Score a player's or team's completed Canasta hand.

    Args:
        melds:               All melds laid on the table this hand.
        hand_cards:          Cards still in hand (not melded) when play ended.
        red_threes:          Red threes that were declared (laid aside face-up).
        went_out:            True if this player/team went out.
        went_out_concealed:  True if the player went out concealed (melded their
                             entire hand in one turn without previously melding).
                             Implies went_out=True.

    Returns:
        HandResult with an itemised breakdown and the total score.
    """
    if went_out_concealed:
        went_out = True

    has_any_meld = len(melds) > 0

    meld_card_points = sum(m.card_points() for m in melds)
    canasta_bonuses = sum(m.canasta_bonus() for m in melds)
    red_three_points = _score_red_threes(red_threes, has_any_meld)

    if went_out_concealed:
        going_out_bonus = GOING_OUT_CONCEALED_BONUS
    elif went_out:
        going_out_bonus = GOING_OUT_BONUS
    else:
        going_out_bonus = 0

    # Red threes already declared are not double-penalised in the hand penalty.
    hand_penalty = -sum(c.point_value() for c in hand_cards if not c.is_red_three())

    total = (
        meld_card_points
        + canasta_bonuses
        + red_three_points
        + going_out_bonus
        + hand_penalty
    )

    return HandResult(
        meld_card_points=meld_card_points,
        canasta_bonuses=canasta_bonuses,
        red_three_points=red_three_points,
        going_out_bonus=going_out_bonus,
        hand_penalty=hand_penalty,
        total=total,
    )


def _score_red_threes(red_threes: List[Card], has_any_meld: bool) -> int:
    count = len(red_threes)
    if count == 0:
        return 0
    points = ALL_RED_THREES_VALUE if count == RED_THREE_COUNT else count * RED_THREE_VALUE
    return points if has_any_meld else -points
