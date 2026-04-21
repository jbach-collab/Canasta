from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from .card import Card, Rank


NATURAL_CANASTA_BONUS = 500
MIXED_CANASTA_BONUS = 300
CANASTA_SIZE = 7


class InvalidMeldError(ValueError):
    pass


@dataclass
class Meld:
    """
    A set of cards of the same natural rank played on the table.

    Rules enforced:
    - Rank must be meldable (not 3s, not jokers).
    - At least 2 natural cards and at least 3 cards total.
    - Wild cards may not outnumber natural cards.
    """

    rank: Rank
    natural_cards: List[Card] = field(default_factory=list)
    wild_cards: List[Card] = field(default_factory=list)

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        if self.rank in (Rank.THREE, Rank.JOKER):
            raise InvalidMeldError(f"Cannot meld {self.rank.name}s as a regular meld")
        if len(self.natural_cards) < 2:
            raise InvalidMeldError("A meld requires at least 2 natural cards")
        if self.total_cards < 3:
            raise InvalidMeldError("A meld requires at least 3 cards total")
        if len(self.wild_cards) > len(self.natural_cards):
            raise InvalidMeldError("Wild cards may not outnumber natural cards in a meld")
        for card in self.natural_cards:
            if card.is_wild():
                raise InvalidMeldError("Wild card placed in natural_cards list")
            if card.rank != self.rank:
                raise InvalidMeldError(
                    f"Natural card rank {card.rank} does not match meld rank {self.rank}"
                )
        for card in self.wild_cards:
            if not card.is_wild():
                raise InvalidMeldError("Non-wild card placed in wild_cards list")

    @property
    def total_cards(self) -> int:
        return len(self.natural_cards) + len(self.wild_cards)

    @property
    def is_canasta(self) -> bool:
        return self.total_cards >= CANASTA_SIZE

    @property
    def is_natural_canasta(self) -> bool:
        return self.is_canasta and len(self.wild_cards) == 0

    @property
    def is_mixed_canasta(self) -> bool:
        return self.is_canasta and len(self.wild_cards) > 0

    def canasta_bonus(self) -> int:
        if self.is_natural_canasta:
            return NATURAL_CANASTA_BONUS
        if self.is_mixed_canasta:
            return MIXED_CANASTA_BONUS
        return 0

    def card_points(self) -> int:
        return sum(c.point_value() for c in self.natural_cards + self.wild_cards)

    def total_meld_points(self) -> int:
        """Canasta bonus plus card point values."""
        return self.canasta_bonus() + self.card_points()
