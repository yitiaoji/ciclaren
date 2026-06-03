"""Constants, enums, and path definitions."""

from enum import Enum
from pathlib import Path
from dataclasses import dataclass
import sys


# ── Paths ──────────────────────────────────────────
APP_DIR = Path.home() / ".cidaren"
DATA_DIR = Path(__file__).parent / "data"

# ── Game Settings ───────────────────────────────────
MAX_ATTEMPTS_IDIOM = 8
MAX_ATTEMPTS_WORD = 6
HINT_PENALTY = 5       # score penalty per hint used
BASE_SCORE = 10        # points per remaining attempt

# ── Vocabulary Settings ─────────────────────────────
DEFAULT_QUIZ_COUNT = 20
DEFAULT_NEW_RATIO = 0.3
MAX_QUIZ_COUNT = 100

# ── Result Enum ─────────────────────────────────────
class Result(Enum):
    CORRECT = "correct"    # right char, right position (green)
    EXISTS = "exists"      # char in word, wrong position (yellow)
    WRONG = "wrong"        # char not in word (gray)


# ── Difficulty Enum ─────────────────────────────────
class Difficulty(Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    ALL = "all"


# ── Color Constants (centralized for dark/light terminal compatibility) ──
@dataclass(frozen=True)
class Colors:
    """ANSI color constants. Use via display.cprint() rather than directly."""
    CORRECT_BG = "GREEN"
    EXISTS_BG = "YELLOW"
    WRONG_BG = "LIGHTBLACK_EX"
    CELL_TEXT = "BLACK"
    HINT = "CYAN"
    SUCCESS = "GREEN"
    ERROR = "RED"
    BORDER = "LIGHTBLACK_EX"
    HEADER = "MAGENTA"
    PROMPT = "CYAN"
    STATS_LABEL = "YELLOW"
    STATS_VALUE = "WHITE"


# ── SRS SM-2 Algorithm Constants ────────────────────
SM2_DEFAULT_EASINESS = 2.5
SM2_MIN_EASINESS = 1.3
SM2_INITIAL_INTERVAL = 1  # days
