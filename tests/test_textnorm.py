"""The shared normalizer (pipeline/textnorm.py): only spelling differences count as "the same"; real changes do not."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
from textnorm import norm, same, word_segments  # noqa: E402


def test_digit_and_number_word_are_the_same():
    # 52-602-01-29: "в срок до 3 месеца" in the bill, "в срок до три месеца" in the committee text
    assert same("(10) Решенията по ал. 2 и 4 се издават в срок до 3 месеца.",
                "(10) Решенията по ал. 2 и 4 се издават в срок до три месеца.")


def test_a_different_number_is_a_change():
    assert not same("в срок до 3 месеца", "в срок до 6 месеца")
    assert not same("„16 или 24“", "„16 или 28“")


def test_abbreviations_case_quotes_and_spacing():
    assert same("глоба от 500 лв.", "глоба от 500 лева")
    assert same("по чл. 5, ал. 2", "по член 5, алинея 2")
    assert same("В  Закона за туризма", "в закон за туризма")
    assert same("думите „30 дни“", 'думите "30 дни"')


def test_thousand_separator():
    assert same("10 346,7 хил. лв.", "10346,7 хил. лв.")


def test_soft_hyphen_and_renumbering():
    assert same("В Данъчно-осигурителния процесуа¬лен кодекс", "В Данъчно-осигурителния процесуален кодекс")
    assert same("§ 50. В Закона за туризма се правят", "§ 51. В Закона за туризма се правят")
    assert not same("§ 50. В Закона за туризма", "§ 51. В Закона за хазарта")


def test_meaning_words_are_not_normalized_away():
    assert not same("министърът може да издаде", "министърът трябва да издаде")
    assert not same("лицата по т. 1 и 2", "лицата по т. 1 или 2")


def test_word_marking_keeps_the_original_text():
    left, right = word_segments("се издават в срок до 3 месеца", "се издават в срок до три месеца")
    assert left == [["се издават в срок до 3 месеца", False]]      # nothing marked, original "3" kept
    assert right == [["се издават в срок до три месеца", False]]
    left, right = word_segments("в срок до 3 месеца", "в срок до 6 месеца")
    assert ["3", True] in left and ["6", True] in right


def test_normalized_form_is_not_for_display():
    assert norm("в срок до 3 месеца") == "в срок до три месеца"


def test_thousand_separator_stays_one_token():
    # EVIDENCE V.1: budget row 1.2 "10 346,7" -> "10 397,8"
    left, right = word_segments("ред 1.2 10 346,7 хил. евро", "ред 1.2 10 397,8 хил. евро")
    assert ["10 346,7", True] in left and ["10 397,8", True] in right
    from diffreport import diff
    assert ["-", "10 346,7"] in diff(["ред 1.2 10 346,7"], ["ред 1.2 10 397,8"])
