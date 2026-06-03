"""Progressive hint system for the Wordle game.

Hints are revealed in order:
1. Definition (词义)
2. Pinyin (拼音)
3. Reveal random characters one at a time
"""

import random
from typing import Optional


class HintProvider:
    """Provides progressive hints for a target word entry."""

    def __init__(self, word_entry: dict):
        """Initialize with a word entry from the data bank.

        Args:
            word_entry: Dict with keys: word, pinyin, definition, difficulty.
        """
        self._entry = word_entry
        self._word: str = word_entry["word"]
        self._pinyin: str = word_entry.get("pinyin", "")
        self._definition: str = word_entry.get("definition", "")
        self._hint_count: int = 0
        self._revealed_positions: set[int] = set()
        self._words_used: set[str] = set()

    @property
    def hint_count(self) -> int:
        """Number of hints already given."""
        return self._hint_count

    @property
    def word_length(self) -> int:
        return len(self._word)

    def get_definition(self) -> str:
        """Return the definition of the target word."""
        return self._definition if self._definition else "（暂无释义）"

    def get_pinyin(self) -> str:
        """Return the pinyin of the target word."""
        return self._pinyin if self._pinyin else "（暂无拼音）"

    def reveal_character(self) -> tuple[int, str]:
        """Reveal one random unrevealed character position.

        Returns:
            Tuple of (position_index, character). Returns (-1, '') if all
            positions have already been revealed.
        """
        unrevealed = [
            i for i in range(len(self._word))
            if i not in self._revealed_positions
        ]
        if not unrevealed:
            return (-1, "")
        pos = random.choice(unrevealed)
        self._revealed_positions.add(pos)
        return (pos + 1, self._word[pos])  # 1-indexed for user display

    def get_next_hint(self) -> str:
        """Get the next progressive hint.

        Progression:
            Hint 1: definition
            Hint 2: pinyin
            Hint 3+: reveal one character per hint

        Returns:
            A formatted hint string to display to the user.
        """
        self._hint_count += 1

        if self._hint_count == 1:
            return f"[TIP] 提示 {self._hint_count}：词义 → {self.get_definition()}"
        elif self._hint_count == 2:
            return f"[TIP] 提示 {self._hint_count}：拼音 → {self.get_pinyin()}"
        else:
            pos, char = self.reveal_character()
            if pos > 0:
                return f"[TIP] 提示 {self._hint_count}：第{pos}个字是「{char}」"
            else:
                return "[TIP] 已经没有更多提示了！"
