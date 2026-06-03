"""SM-2 spaced repetition algorithm.

Tracks per-word state:
    easiness:     multiplier clamped to [1.3, ∞)
    interval:     days until next review
    repetitions:  consecutive correct recalls

Quality scale (user self-rating 0-5):
    5 = perfect recall, no hesitation
    4 = correct after hesitation
    3 = correct with difficulty
    2 = wrong, but answer felt familiar
    1 = wrong, remembered once revealed
    0 = complete blackout

Reference: https://www.supermemo.com/en/blog/application-of-a-computer-to-improve-the-results-obtained-in-working-with-the-supermemo-method
"""

from datetime import date, timedelta

from cidaren.config import SM2_DEFAULT_EASINESS, SM2_MIN_EASINESS, SM2_INITIAL_INTERVAL


def sm2_update(
    quality: int,
    easiness: float = SM2_DEFAULT_EASINESS,
    interval: int = 0,
    repetitions: int = 0,
) -> dict:
    """Apply the SM-2 algorithm for one review.

    Args:
        quality: Self-rated quality of recall (0-5).
        easiness: Current easiness factor (EF).
        interval: Current inter-review interval in days.
        repetitions: Number of consecutive correct responses.

    Returns:
        Dict with keys: easiness, interval, repetitions, next_review (iso date string).
    """
    quality = max(0, min(5, quality))

    if quality < 3:
        # Failed recall — reset
        new_repetitions = 0
        new_interval = SM2_INITIAL_INTERVAL
    else:
        # Successful recall
        new_repetitions = repetitions + 1
        if new_repetitions == 1:
            new_interval = 1
        elif new_repetitions == 2:
            new_interval = 6
        else:
            new_interval = round(interval * easiness)

    # Update easiness factor
    new_easiness = easiness + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    new_easiness = max(SM2_MIN_EASINESS, new_easiness)

    next_review_date = date.today() + timedelta(days=new_interval)

    return {
        "easiness": round(new_easiness, 2),
        "interval": new_interval,
        "repetitions": new_repetitions,
        "next_review": next_review_date.isoformat(),
    }


def is_due(entry: dict, today: date | None = None) -> bool:
    """Check if a word is due for review today."""
    if today is None:
        today = date.today()
    next_review_str = entry.get("next_review")
    if not next_review_str:
        return True  # new word
    next_review = date.fromisoformat(next_review_str)
    return next_review <= today


def is_new(entry: dict) -> bool:
    """Check if a word has never been reviewed."""
    return entry.get("repetitions", 0) == 0 and not entry.get("next_review")
