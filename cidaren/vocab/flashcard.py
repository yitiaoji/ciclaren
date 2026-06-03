"""Flashcard review mode — show word, guess meaning, self-rate."""

from cidaren.display import cprint, clear_screen, print_banner
from cidaren.vocab.srs import sm2_update


def run_flashcard_session(
    words: list[dict],
    level: str,
    srs_state: dict,
) -> dict:
    """Run a flashcard review session.

    Args:
        words: List of word entries to review.
        level: 'cet4' or 'cet6'.
        srs_state: Current SRS state dict (mutated in place).

    Returns:
        Dict with session summary: total, correct_ratings, avg_quality.
    """
    total = len(words)
    ratings = []
    correct_count = 0

    for idx, entry in enumerate(words):
        clear_screen()
        print_banner(f"[FLASHCARD] 闪卡模式 · {level.upper()} · {idx + 1}/{total}")

        word = entry["word"]
        phonetic = entry.get("phonetic", "")
        definition = entry.get("definition", "")
        pos = entry.get("pos", "")
        example = entry.get("example", "")
        example_cn = entry.get("example_cn", "")

        # Show front of card (the word)
        cprint(f"\n  [WORD] 单词:", fg="CYAN")
        cprint(f"     {word}", fg="WHITE", style="BRIGHT")
        if phonetic:
            cprint(f"     {phonetic}", fg="LIGHTBLACK_EX")
        if pos:
            cprint(f"     [{pos}]", fg="LIGHTBLACK_EX")

        input("\n  按回车看答案...")

        # Show back of card (definition and example)
        cprint(f"\n  [DEF] 释义:", fg="GREEN")
        cprint(f"     {definition}", fg="WHITE", style="BRIGHT")
        if example:
            cprint(f"\n  [EX] 例句:", fg="CYAN")
            cprint(f"     {example}", fg="WHITE")
            if example_cn:
                cprint(f"     {example_cn}", fg="LIGHTBLACK_EX")

        # Self-rating
        print()
        cprint("  你记住了吗？请评分：", fg="YELLOW")
        cprint("    5 = 完全掌握    4 = 基本记住", fg="WHITE")
        cprint("    3 = 有些困难    2 = 不太熟    1 = 完全忘记    0 = 完全不懂", fg="WHITE")
        print()

        quality = None
        while quality is None:
            try:
                raw = input("  评分 (0-5)> ").strip()
                q = int(raw)
                if 0 <= q <= 5:
                    quality = q
                else:
                    cprint("  请输入0到5之间的数字。", fg="RED")
            except (ValueError, EOFError):
                if raw == "":
                    quality = 3  # default: moderate
                else:
                    cprint("  请输入有效的数字。", fg="RED")

        # Update SRS
        key = f"{level}:{word}"
        old = srs_state.get(key, {})
        srs_state[key] = sm2_update(
            quality=quality,
            easiness=old.get("easiness", 2.5),
            interval=old.get("interval", 0),
            repetitions=old.get("repetitions", 0),
        )

        ratings.append(quality)
        if quality >= 4:
            correct_count += 1

        # Feedback
        if quality >= 4:
            feedback = "[GOOD] 很棒！"
            color = "GREEN"
        elif quality >= 2:
            feedback = "[OK] 继续加油！"
            color = "YELLOW"
        else:
            feedback = "[WORK] 需要多复习！"
            color = "RED"
        cprint(f"  {feedback}", fg=color)
        input("  按回车继续...")

    return {
        "total": total,
        "correct_ratings": correct_count,
        "avg_quality": f"{sum(ratings) / len(ratings):.1f}" if ratings else "N/A",
        "ratings": ratings,
    }
