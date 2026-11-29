"""The paragraph window of a passenger signal ends where the bill's own text ends (pipeline/signals.py paragraph_end)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
from signals import NEW_RULES, paragraph_end  # noqa: E402

BILL = [
    "§ 4. В Закона за търговския регистър и регистъра на юридическите лица с нестопанска цел (обн., ДВ, бр. 34 от 2006 г.) в чл. 2 думите „чл. 5“ се заменят с „чл. 6“.",
    "ВНОСИТЕЛИ:",
    "Иван Иванов",
    "М О Т И В И",
    "С промените се въвеждат такси за вписване и глоба до 5000 лв.",
]


def window(lines, i=0):
    return " ".join(lines[i:paragraph_end(lines, i)])


def test_last_paragraph_stops_before_signatures_and_memorandum():
    assert window(BILL) == BILL[0]
    assert not NEW_RULES.search(window(BILL))          # the memorandum's "такси" / "глоба" no longer count


def test_memorandum_heading_variants_end_the_bill():
    for heading in ("МОТИВИ", "Мотиви към проекта на Закон за изменение", "Частична предварителна оценка на въздействието",
                    "Вносители:", "ВНОСИТЕЛ:", "ПРЕДСЕДАТЕЛ НА НАРОДНОТО СЪБРАНИЕ"):
        assert paragraph_end(["§ 1. В Закона за X се правят изменения.", heading, "глоба"], 0) == 1, heading


def test_next_paragraph_and_annex():
    lines = ["§ 1. В Закона за X (обн., ДВ) се създава чл. 5:", "„Чл. 5. Такса …“", "§ 2. Законът влиза в сила."]
    assert paragraph_end(lines, 0) == 2
    # an annex belongs to the law: it does not end the paragraph window
    assert paragraph_end(["§ 9. В Закона за бюджета (обн., ДВ) се правят изменения:", "Приложение № 1", "ред"], 0) == 3


def test_a_real_new_rule_in_the_paragraph_still_counts():
    lines = ["§ 3. В Закона за хазарта (обн., ДВ) се създава чл. 10а:", "„Чл. 10а. Годишна такса 6 000 евро.“", "МОТИВИ", "текст"]
    assert NEW_RULES.search(window(lines))
