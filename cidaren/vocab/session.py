"""Learning session orchestration — selects words and dispatches to mode handlers."""

import random
from datetime import date

from cidaren.data.loader import WordBank
from cidaren.vocab.srs import is_due, is_new
from cidaren.vocab.flashcard import run_flashcard_session
from cidaren.vocab.quiz import run_quiz_session
from cidaren.display import cprint, clear_screen, print_banner
from cidaren.storage import manager as storage


def run_learning_session(
    word_bank: WordBank,
    level: str,
    mode: str,
    count: int = 20,
    new_ratio: float = 0.3,
):
    """Run a complete vocabulary learning session.

    Args:
        word_bank: The loaded WordBank for this level.
        level: 'cet4' or 'cet6'.
        mode: 'flashcard' or 'quiz'.
        count: Number of words to study.
        new_ratio: Fraction of words that should be new (vs review).
    """
    srs_state = storage.load_srs_state()
    all_entries = word_bank.entries
    today = date.today()

    # Separate into review (due) and new words
    due_words = []
    new_words_pool = []

    for entry in all_entries:
        key = f"{level}:{entry['word']}"
        srs_entry = srs_state.get(key)
        if srs_entry and is_due(srs_entry, today):
            due_words.append(entry)
        elif not srs_entry or is_new(srs_entry):
            new_words_pool.append(entry)

    # Build study queue
    random.shuffle(due_words)
    random.shuffle(new_words_pool)

    num_new = min(int(count * new_ratio), len(new_words_pool))
    num_review = min(count - num_new, len(due_words))

    # If not enough review words, fill with new
    if num_review < count - num_new:
        num_new = min(count - num_review, len(new_words_pool))

    study_queue = due_words[:num_review] + new_words_pool[:num_new]
    random.shuffle(study_queue)

    if not study_queue:
        cprint("  当前没有需要学习的单词。", fg="YELLOW")
        input("  按回车返回主菜单...")
        return

    # Display pre-session info
    clear_screen()
    mode_str = "闪卡模式" if mode == "flashcard" else "选择题测验"
    print_banner(f"[LEARN] 词汇学习 · {level.upper()} · {mode_str}")
    cprint(f"  共 {len(study_queue)} 个单词 "
           f"（复习 {num_review} 个 + 新词 {len(study_queue) - num_review} 个）",
           fg="CYAN")
    print()
    input("  按回车开始学习...")

    # Run the appropriate mode
    if mode == "flashcard":
        summary = run_flashcard_session(study_queue, level, srs_state)
    else:
        summary = run_quiz_session(study_queue, all_entries, level, srs_state)

    # Save SRS state
    storage.save_srs_state(srs_state)

    # Display summary
    clear_screen()
    print_banner("[SUMMARY] 学习总结", "GREEN")

    if mode == "flashcard":
        cprint(f"  总单词数:    {summary['total']}", fg="WHITE")
        cprint(f"  掌握(≥4分): {summary['correct_ratings']}", fg="GREEN")
        cprint(f"  平均评分:    {summary['avg_quality']}/5.0", fg="YELLOW")
    else:
        cprint(f"  总题数:    {summary['total']}", fg="WHITE")
        cprint(f"  正确:      {summary['correct']}", fg="GREEN")
        cprint(f"  错误:      {summary['wrong']}", fg="RED")
        cprint(f"  正确率:    {summary['accuracy']}", fg="YELLOW")

    print()
    input("  按回车返回主菜单...")
