from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Suit(Enum):
    CLUBS = "C"
    DIAMONDS = "D"
    HEARTS = "H"
    SPADES = "S"


class Rank(Enum):
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5
    SIX = 6
    SEVEN = 7
    EIGHT = 8
    NINE = 9
    TEN = 10
    JACK = 11
    QUEEN = 12
    KING = 13
    ACE = 14
    JOKER = 15


# Point value of each card when counted in melds or as penalties.
POINT_VALUES: dict[Rank, int] = {
    Rank.JOKER: 50,
    Rank.ACE: 20,
    Rank.TWO: 20,
    Rank.KING: 10,
    Rank.QUEEN: 10,
    Rank.JACK: 10,
    Rank.TEN: 10,
    Rank.NINE: 10,
    Rank.EIGHT: 10,
    Rank.SEVEN: 5,
    Rank.SIX: 5,
    Rank.FIVE: 5,
    Rank.FOUR: 5,
    Rank.THREE: 5,  # black 3s; red 3s scored separately
}


@dataclass(frozen=True)
class Card:
    rank: Rank
    suit: Optional[Suit] = None  # None only for jokers

    def is_joker(self) -> bool:
        return self.rank == Rank.JOKER

    def is_wild(self) -> bool:
        return self.rank in (Rank.JOKER, Rank.TWO)

    def is_red_three(self) -> bool:
        return self.rank == Rank.THREE and self.suit in (Suit.DIAMONDS, Suit.HEARTS)

    def is_black_three(self) -> bool:
        return self.rank == Rank.THREE and self.suit in (Suit.CLUBS, Suit.SPADES)

    def point_value(self) -> int:
        return POINT_VALUES.get(self.rank, 0)

    def __repr__(self) -> str:
        if self.is_joker():
            return "Joker"
        return f"{self.rank.name.capitalize()}{self.suit.value if self.suit else ''}"
