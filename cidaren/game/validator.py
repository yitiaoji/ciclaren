"""Input validation for Chinese word guesses."""

import re
from typing import Optional

from cidaren.data.loader import WordBank

# CJK Unified Ideographs range
_CJK_RE = re.compile(r"^[一-鿿]+$")


def validate_guess(
    guess: str,
    word_length: int,
    word_bank: Optional[WordBank] = None,
    strict: bool = False,
) -> Optional[str]:
    """Validate a user's guess. Returns None if valid, or an error message string.

    Args:
        guess: The user's input string.
        word_length: Expected number of characters.
        word_bank: Optional WordBank — checked if strict mode is on.
        strict: If True, the guess must exist in the word bank.

    Returns:
        None if valid; otherwise an error message string to display.
    """
    guess = guess.strip()

    if not guess:
        return "输入不能为空，请输入一个词语。"

    if len(guess) != word_length:
        return f"请输入恰好 {word_length} 个字（你输入了 {len(guess)} 个字）。"

    if not _CJK_RE.match(guess):
        return "只允许输入中文字符。"

    if strict and word_bank is not None and not word_bank.contains(guess):
        return f"「{guess}」不在词库中，请换一个词试试。"

    return None


def is_special_command(guess: str) -> Optional[str]:
    """Check if the input is a special in-game command.

    Returns:
        'hint' | 'giveup' | 'quit' | None
    """
    cleaned = guess.strip().lower()
    if cleaned in ("/hint", "/h"):
        return "hint"
    if cleaned in ("/giveup", "/gg"):
        return "giveup"
    if cleaned in ("/quit", "/q"):
        return "quit"
    return None
