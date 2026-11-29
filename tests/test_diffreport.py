"""Report parser (pipeline/diffreport.py): the committee text of a renumbered paragraph must not swallow the
submitted text of the next paragraph (52-602-01-22, report 24062, 29 Nov 2026)."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
from diffreport import parse  # noqa: E402

REPORT = [
    "§ 51. (1) За обектите по отменената т. 1 на чл. 6, ал. 1 сроковете се броят от датата на договора.",
    "Комисията подкрепя по принцип текста на вносителя и предлага следната редакция на § 51, който става § 52:",
    "§ 52. (1) За обектите по отменената т. 1 на чл. 6, ал. 1 сроковете се изчисляват от датата на договора.",
    "§ 52. В Закона за енергетиката (обн., ДВ, бр. 107 от 2003 г.; изм., бр. 18 от 2004 г.) се правят следните изменения:",
    "1. В чл. 2, ал. 1 се създават т. 17 и 18.",
    "Комисията подкрепя по принцип текста на вносителя и предлага следната редакция на § 52, който става § 53:",
    "§ 53. В Закона за енергетиката (обн., ДВ, бр. 107 от 2003 г.; изм., бр. 18 от 2004 г.) се правят следните изменения:",
    "1. В чл. 2, ал. 1 се създават т. 17 и 18.",
]


def test_second_paragraph_with_the_same_number_starts_the_next_submitted_text():
    units = parse(REPORT)["units"]
    u51, u52 = units[0], units[1]
    assert u51["committee_text"] == [REPORT[2]]                        # only the committee's own § 52
    assert u52["bill_text_lines"][0].startswith("§ 52. В Закона за енергетиката")   # the bill's § 52 is back
    assert u52["committee_text"][0].startswith("§ 53. В Закона за енергетиката")


def test_a_committee_text_with_several_different_paragraphs_stays_whole():
    lines = ["Комисията предлага да се създадат нови § 44 и 45:", "§ 44. В Закона за публичните предприятия се правят изменения:",
             "1. В чл. 5 ал. 2 се отменя.", "§ 45. Законът влиза в сила от 1 януари 2027 г."]
    units = parse(lines)["units"]
    assert len(units[0]["committee_text"]) == 3


def test_the_bills_own_law_comes_from_its_title():
    from diffreport import title_law
    assert title_law("Законопроект за изменение и допълнение на Изборния кодекс") == "Изборния кодекс"
    assert title_law("Законопроект за изменениe и допълнениe на Закона за отбраната") == "Закон за отбраната"   # Latin "e"
    assert title_law("Законопроект за държавния бюджет на Република България за 2026 г.") is None
