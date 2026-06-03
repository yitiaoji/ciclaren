"""Game engine — state machine and main game loop for Chinese Wordle."""

from typing import Optional

from cidaren.config import Result, HINT_PENALTY, BASE_SCORE
from cidaren.game.checker import compare
from cidaren.game.validator import validate_guess, is_special_command
from cidaren.game.hints import HintProvider
from cidaren.data.loader import WordBank
from cidaren.display import (
    cprint, clear_screen, draw_grid, print_banner,
)
from cidaren.storage import manager as storage


class GameEngine:
    """Manages the state of a single Wordle game session."""

    def __init__(
        self,
        target_entry: dict,
        max_attempts: int,
        hint_provider: HintProvider,
    ):
        self.target_word: str = target_entry["word"]
        self.word_length: int = len(self.target_word)
        self.max_attempts: int = max_attempts
        self.hints: HintProvider = hint_provider
        self._guesses: list[tuple[str, list[Result]]] = []
        self._finished: bool = False
        self._won: bool = False
        self._hints_used: int = 0

    @property
    def attempts_used(self) -> int:
        return len(self._guesses)

    @property
    def attempts_left(self) -> int:
        return self.max_attempts - self.attempts_used

    @property
    def is_finished(self) -> bool:
        return self._finished

    @property
    def won(self) -> bool:
        return self._won

    def submit_guess(self, guess: str) -> list[Result]:
        """Submit a guess. Returns the comparison results.

        Raises:
            ValueError: If the game is already finished.
        """
        if self._finished:
            raise ValueError("Game is already finished.")
        results = compare(guess, self.target_word)
        self._guesses.append((guess, results))
        if all(r == Result.CORRECT for r in results):
            self._finished = True
            self._won = True
        elif self.attempts_used >= self.max_attempts:
            self._finished = True
            self._won = False
        return results

    def request_hint(self) -> str:
        """Request a hint. Returns the hint text."""
        self._hints_used += 1
        return self.hints.get_next_hint()

    def calculate_score(self, difficulty: int = 1) -> int:
        """Calculate score based on attempts used, hints, and difficulty."""
        if not self._won:
            return 0
        base = (self.max_attempts - self.attempts_used + 1) * BASE_SCORE
        base *= difficulty
        penalty = self._hints_used * HINT_PENALTY
        return max(0, base - penalty)


def run_game_loop(
    target_entry: dict,
    max_attempts: int,
    mode: str,
    word_bank: Optional[WordBank] = None,
    strict: bool = False,
    no_hints: bool = False,
):
    """Run the main game loop.

    Args:
        target_entry: The word entry to guess (dict with word, pinyin, definition, difficulty).
        max_attempts: Maximum number of guesses allowed.
        mode: 'idiom' or 'word' (for display and storage).
        word_bank: Optional WordBank for strict-mode validation.
        strict: If True, guesses must exist in the word bank.
        no_hints: If True, hints are disabled.
    """
    hint_provider = HintProvider(target_entry)
    engine = GameEngine(target_entry, max_attempts, hint_provider)
    difficulty = target_entry.get("difficulty", 1)

    while not engine.is_finished:
        clear_screen()
        mode_str = "成语" if mode == "idiom" else "词语"
        print_banner(f"词达人 · {mode_str} · 难度: {'*' * difficulty}")

        # Show game info
        cprint(f"  字长: {engine.word_length} 字  |  "
               f"剩余尝试: {engine.attempts_left}/{engine.max_attempts}  |  "
               f"提示已用: {engine._hints_used} 次",
               fg="CYAN")
        if no_hints:
            cprint("  (提示已禁用)", fg="LIGHTBLACK_EX")
        else:
            cprint("  输入 /hint 获取提示  /giveup 放弃  /quit 退出", fg="LIGHTBLACK_EX")
        print()

        # Draw the grid
        draw_grid(engine._guesses, engine.word_length, max_attempts)

        # Get user input
        try:
            user_input = input("  你的猜测> ").strip()
        except (EOFError, KeyboardInterrupt):
            cprint("\n  游戏已中断。再见！", fg="RED")
            return

        # Check for special commands
        cmd = is_special_command(user_input)
        if cmd == "hint":
            if no_hints:
                cprint("  [!] 提示功能已禁用。", fg="RED")
                input("  按回车继续...")
                continue
            hint_text = engine.request_hint()
            cprint(f"  {hint_text}", fg="CYAN")
            input("  按回车继续...")
            continue
        elif cmd == "giveup":
            engine._finished = True
            engine._won = False
            break
        elif cmd == "quit":
            cprint("  游戏已退出。", fg="RED")
            return

        # Validate the guess
        error = validate_guess(user_input, engine.word_length, word_bank, strict)
        if error:
            cprint(f"  [!] {error}", fg="RED")
            input("  按回车继续...")
            continue

        # Submit and get results
        results = engine.submit_guess(user_input)

        # Check win/loss after last attempt
        if engine.is_finished:
            clear_screen()
            draw_grid(engine._guesses, engine.word_length, max_attempts)
            break

    # ── End-of-game display ──
    clear_screen()
    draw_grid(engine._guesses, engine.word_length, max_attempts)

    score = engine.calculate_score(difficulty)

    if engine.won:
        print_banner("[WIN] 恭喜你猜对了！", "GREEN")
        cprint(f"  答案: {engine.target_word}", fg="GREEN", style="BRIGHT")
        cprint(f"  用了 {engine.attempts_used} 次猜测", fg="CYAN")
        if engine._hints_used > 0:
            cprint(f"  使用了 {engine._hints_used} 个提示", fg="CYAN")
        cprint(f"  得分: {score} 分", fg="YELLOW", style="BRIGHT")
    else:
        print_banner("[LOSE] 很遗憾，没有猜出来", "RED")
        cprint(f"  正确答案是: {engine.target_word}", fg="RED", style="BRIGHT")
        cprint(f"  释义: {target_entry.get('definition', '暂无')}", fg="CYAN")
        cprint(f"  拼音: {target_entry.get('pinyin', '暂无')}", fg="CYAN")

    # Record result
    try:
        storage.record_game_result(
            mode=mode,
            target=engine.target_word,
            attempts_used=engine.attempts_used,
            max_attempts=max_attempts,
            won=engine.won,
            hints_used=engine._hints_used,
            score=score,
        )
    except OSError:
        pass  # silently ignore storage errors

    print()
    input("  按回车返回主菜单...")
