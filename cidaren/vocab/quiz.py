"""Multiple-choice quiz mode for vocabulary learning."""

import random

from cidaren.display import cprint, clear_screen, print_banner
from cidaren.vocab.srs import sm2_update


def _generate_choices(correct_entry: dict, word_bank: list[dict], n: int = 4) -> list[dict]:
    """Generate multiple choice options: 1 correct + (n-1) distractors."""
    distractors = [e for e in word_bank if e["word"] != correct_entry["word"]]
    if len(distractors) < n - 1:
        chosen = [correct_entry] + random.sample(distractors, len(distractors))
    else:
        chosen = [correct_entry] + random.sample(distractors, n - 1)
    random.shuffle(chosen)
    return chosen


def run_quiz_session(
    words: list[dict],
    word_bank_entries: list[dict],
    level: str,
    srs_state: dict,
) -> dict:
    """Run a multiple-choice quiz session.

    Args:
        words: List of word entries to quiz on.
        word_bank_entries: Full word bank (for generating distractors).
        level: 'cet4' or 'cet6'.
        srs_state: Current SRS state dict (mutated in place).

    Returns:
        Dict with session summary: total, correct, wrong, accuracy.
    """
    total = len(words)
    correct_count = 0
    wrong_count = 0
    labels = ["A", "B", "C", "D"]

    for idx, entry in enumerate(words):
        clear_screen()
        print_banner(f"[QUIZ] 选择题测验 · {level.upper()} · {idx + 1}/{total}")

        word = entry["word"]
        definition = entry.get("definition", "")
        phonetic = entry.get("phonetic", "")

        choices = _generate_choices(entry, word_bank_entries, n=4)

        # Display the question
        cprint(f"\n  词义:", fg="CYAN")
        cprint(f"    {definition}", fg="WHITE", style="BRIGHT")
        if phonetic:
            cprint(f"    音标: {phonetic}", fg="LIGHTBLACK_EX")
        print()

        # Display choices
        for i, choice in enumerate(choices):
            label = labels[i]
            is_correct = choice["word"] == word
            cprint(f"    {label}) {choice['word']}", fg="WHITE")

        print()
        cprint("  输入选项字母 (A/B/C/D) 或 /quit 退出", fg="LIGHTBLACK_EX")

        # Get answer
        user_choice = None
        while user_choice is None:
            try:
                raw = input("  你的答案> ").strip().upper()
            except (EOFError, KeyboardInterrupt):
                return {
                    "total": total,
                    "correct": correct_count,
                    "wrong": wrong_count + (total - correct_count - wrong_count),
                    "accuracy": f"{correct_count / total * 100:.1f}%",
                    "finished": False,
                }

            if raw == "/QUIT":
                return {
                    "total": total,
                    "correct": correct_count,
                    "wrong": wrong_count,
                    "accuracy": f"{correct_count / (correct_count + wrong_count) * 100:.1f}%"
                    if (correct_count + wrong_count) > 0 else "N/A",
                    "finished": False,
                }

            if raw in labels:
                idx_label = labels.index(raw)
                user_choice = choices[idx_label]
            elif raw:
                # Allow typing the full word
                for c in choices:
                    if c["word"].upper() == raw:
                        user_choice = c
                        break
                if user_choice is None:
                    cprint("  请输入 A/B/C/D 或完整的单词。", fg="RED")

        # Check answer
        is_correct_ans = user_choice["word"] == word

        if is_correct_ans:
            correct_count += 1
            quality = 4
            cprint(f"\n  [OK] 正确！答案就是 {word}", fg="GREEN")
        else:
            wrong_count += 1
            quality = 2
            cprint(f"\n  [X] 错误！正确答案是 {word}", fg="RED")

        # Show full entry
        cprint(f"     {entry.get('definition', '')}", fg="CYAN")
        if entry.get("example"):
            cprint(f"     [EX] {entry['example']}", fg="LIGHTBLACK_EX")

        # Update SRS
        key = f"{level}:{word}"
        old = srs_state.get(key, {})
        srs_state[key] = sm2_update(
            quality=quality,
            easiness=old.get("easiness", 2.5),
            interval=old.get("interval", 0),
            repetitions=old.get("repetitions", 0),
        )

        print()
        cprint(f"  当前正确率: {correct_count}/{idx + 1} "
               f"({correct_count / (idx + 1) * 100:.1f}%)", fg="YELLOW")
        input("  按回车继续...")

    return {
        "total": total,
        "correct": correct_count,
        "wrong": wrong_count,
        "accuracy": f"{correct_count / total * 100:.1f}%",
        "finished": True,
    }
