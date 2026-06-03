"""Persistence layer for game history, SRS state, and statistics.

All user data lives in ~/.cidaren/ as JSON files:
    ~/.cidaren/
    ├── game_history.json   # Array of game results
    ├── srs.json            # SM-2 spaced repetition state
    └── stats.json          # Aggregate statistics

Uses atomic writes (temp file + rename) to prevent corruption.
"""

import json
import os
import tempfile
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from cidaren.config import APP_DIR


# ── Helpers ─────────────────────────────────────────

def _ensure_app_dir():
    """Create ~/.cidaren/ if it does not exist."""
    APP_DIR.mkdir(parents=True, exist_ok=True)


def _atomic_write(path: Path, data):
    """Write JSON data atomically: write to temp file, then rename."""
    _ensure_app_dir()
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=APP_DIR,
        delete=False,
        suffix=".json",
    ) as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        tmp_name = f.name
    os.replace(tmp_name, path)  # atomic on same filesystem


def _load_json(path: Path, default=None):
    """Load a JSON file. Returns default if file does not exist or is corrupt."""
    if not path.exists():
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return default


# ── Game History ────────────────────────────────────

def get_history_path() -> Path:
    return APP_DIR / "game_history.json"


def record_game_result(
    mode: str,
    target: str,
    attempts_used: int,
    max_attempts: int,
    won: bool,
    hints_used: int = 0,
    score: int = 0,
):
    """Record a completed game result to the history file.

    Args:
        mode: 'idiom' or 'word'
        target: The target word/idiom
        attempts_used: Number of guesses made
        max_attempts: Maximum allowed guesses
        won: Whether the player won
        hints_used: Number of hints requested
        score: Final score
    """
    history = _load_json(get_history_path(), default=[])
    history.append({
        "date": date.today().isoformat(),
        "timestamp": datetime.now().isoformat(),
        "mode": mode,
        "target": target,
        "attempts_used": attempts_used,
        "max_attempts": max_attempts,
        "won": won,
        "hints_used": hints_used,
        "score": score,
    })
    _atomic_write(get_history_path(), history)
    _update_game_stats()


def get_game_history() -> list[dict]:
    """Return the list of all past game results."""
    return _load_json(get_history_path(), default=[])


# ── Statistics ──────────────────────────────────────

def get_stats_path() -> Path:
    return APP_DIR / "stats.json"


def _update_game_stats():
    """Recalculate aggregate game statistics from history."""
    history = get_game_history()
    total = len(history)
    wins = sum(1 for g in history if g.get("won", False))
    games_won = [g for g in history if g.get("won", False)]

    current_streak = 0
    for g in reversed(history):
        if g.get("won", False):
            current_streak += 1
        else:
            break

    best_streak = 0
    streak = 0
    for g in history:
        if g.get("won", False):
            streak += 1
            best_streak = max(best_streak, streak)
        else:
            streak = 0

    stats = {
        "total_games": total,
        "wins": wins,
        "losses": total - wins,
        "win_rate": f"{wins / total * 100:.1f}%" if total > 0 else "N/A",
        "current_streak": current_streak,
        "best_streak": best_streak,
        "avg_attempts": (
            f"{sum(g['attempts_used'] for g in games_won) / len(games_won):.1f}"
            if games_won else "N/A"
        ),
        "total_score": sum(g.get("score", 0) for g in history),
        "words_learned": 0,  # Updated by vocab mode
    }
    _atomic_write(get_stats_path(), stats)


def get_stats() -> dict:
    """Return aggregate statistics dict."""
    return _load_json(get_stats_path(), default={
        "total_games": 0,
        "wins": 0,
        "losses": 0,
        "win_rate": "N/A",
        "current_streak": 0,
        "best_streak": 0,
        "avg_attempts": "N/A",
        "total_score": 0,
        "words_learned": 0,
    })


# ── SRS State ───────────────────────────────────────

def get_srs_path() -> Path:
    return APP_DIR / "srs.json"


def load_srs_state() -> dict:
    """Load the SRS state dict. Keys are 'level:word', values are SRS fields."""
    return _load_json(get_srs_path(), default={})


def save_srs_state(state: dict):
    """Save the SRS state dict."""
    _atomic_write(get_srs_path(), state)


def get_srs_entry(level: str, word: str) -> Optional[dict]:
    """Get the SRS entry for a specific word."""
    state = load_srs_state()
    key = f"{level}:{word}"
    return state.get(key)


def set_srs_entry(level: str, word: str, entry: dict):
    """Set/update the SRS entry for a specific word."""
    state = load_srs_state()
    key = f"{level}:{word}"
    state[key] = entry
    save_srs_state(state)


# ── Reset ───────────────────────────────────────────

def reset_game_data():
    """Delete game history and stats."""
    for path in [get_history_path(), get_stats_path()]:
        if path.exists():
            path.unlink()


def reset_learn_data():
    """Delete SRS state."""
    path = get_srs_path()
    if path.exists():
        path.unlink()


def reset_all():
    """Delete all user data."""
    reset_game_data()
    reset_learn_data()
