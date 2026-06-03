"""Main CLI entry point — argparse subcommand tree and dispatch."""

import argparse
import sys

from cidaren import __version__
from cidaren.config import MAX_ATTEMPTS_IDIOM, MAX_ATTEMPTS_WORD
from cidaren.display import cprint, clear_screen, print_banner, init_colors
from cidaren.data.loader import load_idioms, load_words, load_cet4, load_cet6
from cidaren.game.engine import run_game_loop
from cidaren.vocab.session import run_learning_session
from cidaren.storage import manager as storage


# ── Handler: game ───────────────────────────────────

def _handle_game(args):
    """Handle the 'game' subcommand."""
    mode = args.mode  # 'idiom' or 'word'

    if mode == "idiom":
        bank = load_idioms()
        max_attempts = args.max_attempts or MAX_ATTEMPTS_IDIOM
    else:
        bank = load_words()
        max_attempts = args.max_attempts or MAX_ATTEMPTS_WORD

    # Filter by difficulty
    difficulty = args.difficulty or "all"
    filtered = bank.filter_by_difficulty(difficulty)

    if not filtered:
        cprint(f"  词库中没有难度为 '{difficulty}' 的词汇。", fg="RED")
        sys.exit(1)

    # Pick a random target
    entry = filtered.random_pick(1)[0]

    run_game_loop(
        target_entry=entry,
        max_attempts=max_attempts,
        mode=mode,
        word_bank=filtered if args.strict else None,
        strict=args.strict,
        no_hints=args.no_hints,
    )


# ── Handler: learn ──────────────────────────────────

def _handle_learn(args):
    """Handle the 'learn' subcommand."""
    level = args.level  # 'cet4' or 'cet6'
    mode = args.mode or "quiz"

    if level == "cet4":
        bank = load_cet4()
    else:
        bank = load_cet6()

    if not bank:
        cprint(f"  {level.upper()} 词库为空。", fg="RED")
        sys.exit(1)

    count = min(args.count or 20, 100)

    run_learning_session(
        word_bank=bank,
        level=level,
        mode=mode,
        count=count,
        new_ratio=args.new_ratio or 0.3,
    )


# ── Handler: stats ──────────────────────────────────

def _handle_stats(args):
    """Handle the 'stats' subcommand."""
    clear_screen()
    print_banner("[STATS] 词达人 · 学习统计")

    # Game stats
    if not args.learn_only:
        stats = storage.get_stats()
        cprint("  [GAME] 猜词游戏统计", fg="CYAN", style="BRIGHT")
        print(f"    总场次:     {stats.get('total_games', 0)}")
        print(f"    胜利:       {stats.get('wins', 0)}")
        print(f"    失败:       {stats.get('losses', 0)}")
        print(f"    胜率:       {stats.get('win_rate', 'N/A')}")
        print(f"    当前连胜:   {stats.get('current_streak', 0)}")
        print(f"    最佳连胜:   {stats.get('best_streak', 0)}")
        print(f"    总得分:     {stats.get('total_score', 0)}")
        print()

    # Learning stats
    if not args.game_only:
        srs = storage.load_srs_state()
        total_words = len(srs)
        due_today = 0
        for key, entry in srs.items():
            from cidaren.vocab.srs import is_due
            if is_due(entry):
                due_today += 1

        cprint("  [LEARN] 词汇学习统计", fg="CYAN", style="BRIGHT")
        print(f"    已学单词:   {total_words}")
        print(f"    今日待复习: {due_today}")
        print()

    input("  按回车返回主菜单...")


# ── Handler: reset ──────────────────────────────────

def _handle_reset(args):
    """Handle the 'reset' subcommand."""
    if args.all:
        cprint("  [!] 确定要重置所有数据吗？此操作不可撤销！", fg="RED")
        confirm = input("  输入 YES 确认: ").strip()
        if confirm == "YES":
            storage.reset_all()
            cprint("  [OK] 所有数据已重置。", fg="GREEN")
        else:
            cprint("  操作已取消。", fg="CYAN")
    elif args.game:
        cprint("  [!] 确定要重置游戏记录吗？", fg="YELLOW")
        confirm = input("  输入 YES 确认: ").strip()
        if confirm == "YES":
            storage.reset_game_data()
            cprint("  [OK] 游戏记录已重置。", fg="GREEN")
        else:
            cprint("  操作已取消。", fg="CYAN")
    elif args.learn:
        cprint("  [!] 确定要重置学习进度吗？", fg="YELLOW")
        confirm = input("  输入 YES 确认: ").strip()
        if confirm == "YES":
            storage.reset_learn_data()
            cprint("  [OK] 学习进度已重置。", fg="GREEN")
        else:
            cprint("  操作已取消。", fg="CYAN")
    else:
        cprint("  请指定要重置的内容：--game, --learn 或 --all", fg="YELLOW")


# ── Main parser ─────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    """Build the full argparse tree."""
    parser = argparse.ArgumentParser(
        prog="cidaren",
        description="词达人 - Chinese Wordle & English Vocabulary Learning CLI",
    )
    parser.add_argument(
        "--version", "-V",
        action="version",
        version=f"cidaren {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", title="命令")

    # ── game ──
    game_parser = subparsers.add_parser("game", help="猜词游戏模式")
    game_parser.add_argument(
        "--mode", "-m",
        choices=["idiom", "word"],
        required=True,
        help="游戏类型: idiom=成语(4字), word=词语(2-3字)",
    )
    game_parser.add_argument(
        "--difficulty", "-d",
        choices=["easy", "medium", "hard", "all"],
        default="all",
        help="难度等级 (默认: all)",
    )
    game_parser.add_argument(
        "--max-attempts", "-a",
        type=int,
        help="最大猜测次数 (成语默认8次, 词语默认6次)",
    )
    game_parser.add_argument(
        "--strict", "-s",
        action="store_true",
        help="严格模式: 猜测必须存在于词库中",
    )
    game_parser.add_argument(
        "--no-hints",
        action="store_true",
        help="禁用提示功能",
    )
    game_parser.set_defaults(func=_handle_game)

    # ── learn ──
    learn_parser = subparsers.add_parser("learn", help="英语词汇学习模式")
    learn_parser.add_argument(
        "--level", "-l",
        choices=["cet4", "cet6"],
        required=True,
        help="词库级别",
    )
    learn_parser.add_argument(
        "--mode", "-m",
        choices=["flashcard", "quiz"],
        default="quiz",
        help="学习模式 (默认: quiz)",
    )
    learn_parser.add_argument(
        "--count", "-c",
        type=int,
        default=20,
        help="每组学习单词数 (默认: 20, 最大: 100)",
    )
    learn_parser.add_argument(
        "--new-ratio", "-n",
        type=float,
        default=0.3,
        help="新词比例 (0.0-1.0, 默认: 0.3)",
    )
    learn_parser.set_defaults(func=_handle_learn)

    # ── stats ──
    stats_parser = subparsers.add_parser("stats", help="查看学习统计")
    stats_parser.add_argument(
        "--game",
        dest="game_only",
        action="store_true",
        help="仅显示游戏统计",
    )
    stats_parser.add_argument(
        "--learn",
        dest="learn_only",
        action="store_true",
        help="仅显示学习统计",
    )
    stats_parser.set_defaults(func=_handle_stats)

    # ── reset ──
    reset_parser = subparsers.add_parser("reset", help="重置数据")
    reset_parser.add_argument(
        "--game",
        action="store_true",
        help="重置游戏记录",
    )
    reset_parser.add_argument(
        "--learn",
        action="store_true",
        help="重置学习进度",
    )
    reset_parser.add_argument(
        "--all",
        action="store_true",
        help="重置所有数据",
    )
    reset_parser.set_defaults(func=_handle_reset)

    return parser


def _show_main_menu():
    """Display the interactive main menu when no arguments are given."""
    clear_screen()
    print_banner("[CiDaRen] 词达人", "MAGENTA")
    cprint("  一个集猜词游戏与英语词汇学习于一体的CLI工具", fg="CYAN")
    print()

    cprint("  [MENU] 可用命令:", fg="YELLOW", style="BRIGHT")
    print()
    cprint("    cidaren game   --mode idiom    猜成语游戏", fg="WHITE")
    cprint("    cidaren game   --mode word     猜词语游戏", fg="WHITE")
    cprint("    cidaren learn  --level cet4    学习CET-4词汇", fg="WHITE")
    cprint("    cidaren learn  --level cet6    学习CET-6词汇", fg="WHITE")
    cprint("    cidaren stats                  查看统计", fg="WHITE")
    cprint("    cidaren reset  --all           重置所有数据", fg="WHITE")
    print()
    cprint("  [TIP] 快速开始:", fg="GREEN", style="BRIGHT")
    print()
    cprint("    cidaren game -m idiom          开始猜成语", fg="WHITE")
    cprint("    cidaren learn -l cet4 -m quiz  开始CET-4测验", fg="WHITE")
    print()

    # Interactive prompt
    cprint("  输入命令或参数来启动 (输入 /quit 退出):", fg="CYAN")
    try:
        raw = input("  cidaren> ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return

    if not raw or raw.lower() in ("/quit", "/q", "quit", "exit"):
        return

    # Parse the user's input as if it were command-line args
    parser = build_parser()
    args_list = raw.split()
    try:
        args = parser.parse_args(args_list)
        if hasattr(args, "func"):
            args.func(args)
        else:
            _show_main_menu()
    except SystemExit:
        # argparse calls sys.exit on error; catch and re-show menu
        pass


def main():
    """Main entry point."""
    init_colors()

    parser = build_parser()

    # If no arguments (other than the program name), show interactive menu
    if len(sys.argv) <= 1:
        _show_main_menu()
        return

    try:
        args = parser.parse_args()
        if hasattr(args, "func"):
            args.func(args)
        else:
            _show_main_menu()
    except KeyboardInterrupt:
        cprint("\n  再见！", fg="CYAN")
        sys.exit(0)


if __name__ == "__main__":
    main()
