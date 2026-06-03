"""Colorama initialization and colored output helpers."""

import sys
import os
from typing import Optional

import colorama
from colorama import Fore, Back, Style

from cidaren.config import Colors, Result

# ── Initialization ──────────────────────────────────
_initialized = False


def init_colors():
    """Initialize colorama and fix Windows encoding. Safe to call multiple times."""
    global _initialized
    if not _initialized:
        # Fix Windows console encoding for emoji and CJK characters
        if sys.platform == "win32":
            try:
                sys.stdout.reconfigure(encoding="utf-8", errors="replace")
                sys.stderr.reconfigure(encoding="utf-8", errors="replace")
            except (AttributeError, OSError):
                pass
        colorama.init(autoreset=True)
        _initialized = True


def cprint(
    text: str,
    fg: Optional[str] = None,
    bg: Optional[str] = None,
    style: Optional[str] = None,
    end: str = "\n",
):
    """Print colored text. Color names map to colorama Fore/Back/Style attributes.

    Args:
        text: The text to print.
        fg: Foreground color name (e.g. 'RED', 'CYAN').
        bg: Background color name (e.g. 'GREEN', 'YELLOW').
        style: Style name (e.g. 'BRIGHT', 'DIM').
        end: String appended after the text (default: newline).
    """
    init_colors()
    parts = []
    if fg:
        parts.append(getattr(Fore, fg.upper(), ""))
    if bg:
        parts.append(getattr(Back, bg.upper(), ""))
    if style:
        parts.append(getattr(Style, style.upper(), ""))

    prefix = "".join(parts)
    if prefix:
        print(f"{prefix}{text}{Style.RESET_ALL}", end=end)
    else:
        print(text, end=end)


def clear_screen():
    """Clear terminal screen cross-platform."""
    os.system("cls" if sys.platform == "win32" else "clear")


def _cell_bg(result: Result) -> str:
    """Map Result enum to background color name."""
    return {
        Result.CORRECT: Colors.CORRECT_BG,
        Result.EXISTS: Colors.EXISTS_BG,
        Result.WRONG: Colors.WRONG_BG,
    }[result]


# ── Grid Rendering ──────────────────────────────────

def draw_grid(guesses: list, word_length: int, max_attempts: int):
    """Draw the Wordle-style guess grid with box-drawing borders.

    Args:
        guesses: List of (guess_string, list_of_Results) for completed guesses.
        word_length: Number of characters per word.
        max_attempts: Total number of rows (completed + empty).
    """
    init_colors()
    cell_w = 3  # " 字 " format (2 CJK chars + padding)

    # ── Top border ──
    top = "  ┌" + "┬".join("─" * (cell_w + 1) for _ in range(word_length)) + "┐"
    cprint(top, fg=Colors.BORDER)

    # ── Rows ──
    sep = "  ├" + "┼".join("─" * (cell_w + 1) for _ in range(word_length)) + "┤"

    for row_idx in range(max_attempts):
        if row_idx > 0:
            cprint(sep, fg=Colors.BORDER)

        if row_idx < len(guesses):
            g_word, g_results = guesses[row_idx]
            cells = []
            for i, ch in enumerate(g_word):
                cells.append("│")
                bg_color = _cell_bg(g_results[i])
                cells.append(f" {ch} ")
            cells.append("│")
            # Build the full row string then print character by character
            # for proper coloring, or use simpler approach:
            cprint("  ", end="")
            for i, ch in enumerate(g_word):
                cprint("│", fg=Colors.BORDER, end="")
                cprint(f" {ch} ", bg=_cell_bg(g_results[i]), fg=Colors.CELL_TEXT, end="")
            cprint("│", fg=Colors.BORDER)
        else:
            cprint("  ", end="")
            for _ in range(word_length):
                cprint("│", fg=Colors.BORDER, end="")
                cprint("   ", end="")
            cprint("│", fg=Colors.BORDER)

    # ── Bottom border ──
    bottom = "  └" + "┴".join("─" * (cell_w + 1) for _ in range(word_length)) + "┘"
    cprint(bottom, fg=Colors.BORDER)
    print()


def draw_keyboard(used_chars: dict):
    """Draw a compact QWERTY-style keyboard showing used character status.

    Not applicable for Chinese input mode — kept as a placeholder.
    For the English vocabulary quiz, keyboard hints are not needed.
    """
    pass


def print_banner(text: str, color: str = Colors.HEADER):
    """Print a centered, highlighted banner line."""
    cprint(f"\n{'=' * 50}", fg=color)
    cprint(f"  {text}", fg=color, style="BRIGHT")
    cprint(f"{'=' * 50}\n", fg=color)


def print_result_row(guess: str, results: list, label: str = ""):
    """Print a single guess result as a compact colored row (no grid borders).

    Used for non-grid display modes or debugging.
    """
    if label:
        print(f"  {label}: ", end="")
    for i, ch in enumerate(guess):
        cprint(f" {ch} ", bg=_cell_bg(results[i]), fg=Colors.CELL_TEXT, end="")
    print()
