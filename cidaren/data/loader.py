"""Word bank loader for JSON data files.

Usage:
    from cidaren.data.loader import WordBank, load_idioms, load_cet4

    bank = load_idioms()
    easy_words = bank.filter_by_difficulty("easy")
    entry = easy_words.random_pick()[0]
"""

import json
import random
from pathlib import Path
from typing import Optional

from cidaren.config import DATA_DIR, Difficulty


class WordBank:
    """A collection of word entries loaded from a JSON file.

    Each entry is a dict with keys like 'word', 'pinyin', 'definition', 'difficulty'.
    """

    def __init__(self, entries: list[dict]):
        self._entries = entries

    @classmethod
    def from_json(cls, path: Path) -> "WordBank":
        """Load a WordBank from a JSON file."""
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError(f"Expected JSON array in {path}, got {type(data).__name__}")
        return cls(data)

    @property
    def entries(self) -> list[dict]:
        """Return all entries (shallow copy for safety)."""
        return list(self._entries)

    @property
    def size(self) -> int:
        """Number of entries in the bank."""
        return len(self._entries)

    def filter_by_difficulty(self, difficulty) -> "WordBank":
        """Return a new WordBank filtered by difficulty level.

        Args:
            difficulty: Difficulty enum value or string ('easy','medium','hard','all').
                        'all' returns all entries.
        """
        if isinstance(difficulty, str):
            difficulty = Difficulty(difficulty)
        if difficulty == Difficulty.ALL:
            return WordBank(self._entries)
        level = {"easy": 1, "medium": 2, "hard": 3, "all": None}
        target = level.get(difficulty.value, 2)
        filtered = [e for e in self._entries if e.get("difficulty", 2) == target]
        return WordBank(filtered)

    def random_pick(self, n: int = 1) -> list[dict]:
        """Return n random entries (without replacement)."""
        if n > len(self._entries):
            n = len(self._entries)
        return random.sample(self._entries, n)

    def get(self, word: str) -> Optional[dict]:
        """Look up a single word entry by its 'word' field. Returns None if not found."""
        for entry in self._entries:
            if entry.get("word") == word:
                return entry
        return None

    def contains(self, word: str) -> bool:
        """Check if a word exists in the bank."""
        return self.get(word) is not None

    def __len__(self) -> int:
        return self.size

    def __bool__(self) -> bool:
        return self.size > 0


# ── Module-level convenience loaders ─────────────────

def load_idioms() -> WordBank:
    """Load the Chinese idiom (成语) word bank."""
    return WordBank.from_json(DATA_DIR / "idioms.json")


def load_words() -> WordBank:
    """Load the 2-3 character Chinese word bank."""
    return WordBank.from_json(DATA_DIR / "words.json")


def load_cet4() -> WordBank:
    """Load the CET-4 English vocabulary bank."""
    return WordBank.from_json(DATA_DIR / "cet4.json")


def load_cet6() -> WordBank:
    """Load the CET-6 English vocabulary bank."""
    return WordBank.from_json(DATA_DIR / "cet6.json")
