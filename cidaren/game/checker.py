"""Two-pass character comparison algorithm for Wordle-style Chinese word guessing.

Handles duplicate characters correctly:
- Pass 1: Mark exact position matches (CORRECT/green).
- Pass 2: Mark characters that exist but in wrong position (EXISTS/yellow),
  consuming each target character only once.
"""

from cidaren.config import Result


def compare(guess: str, target: str) -> list[Result]:
    """Compare a guess against the target word, returning a Result per character.

    Args:
        guess: The guessed word (must be same length as target).
        target: The target word.

    Returns:
        List of Result values, one per character position.

    Examples:
        >>> r = compare("一生一世", "一心一意")
        >>> r  # [CORRECT, WRONG, CORRECT, WRONG]
        # "一" at pos 0: correct. "生" at pos 1: not in target.
        # "一" at pos 2: correct. "世" at pos 3: not in target.

        >>> r = compare("意想天开", "一心一意")
        >>> r  # [EXISTS, WRONG, WRONG, WRONG]
        # "意" at pos 0: exists at pos 3. Others not in target or already consumed.
    """
    n = len(target)
    if len(guess) != n:
        raise ValueError(
            f"Guess length ({len(guess)}) must match target length ({n})"
        )

    result = [Result.WRONG] * n
    target_chars = list(target)  # mutable copy for consumption tracking

    # Pass 1: exact position matches (CORRECT)
    for i in range(n):
        if guess[i] == target_chars[i]:
            result[i] = Result.CORRECT
            target_chars[i] = None  # consumed

    # Pass 2: character exists but wrong position (EXISTS)
    for i in range(n):
        if result[i] == Result.CORRECT:
            continue
        for j in range(n):
            if target_chars[j] is not None and guess[i] == target_chars[j]:
                result[i] = Result.EXISTS
                target_chars[j] = None  # consumed — one match per target char
                break

    return result
