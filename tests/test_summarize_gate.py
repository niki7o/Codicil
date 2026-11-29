"""The AI-summary gate (pipeline/summarize.py): a summary may only use numbers, months, references and law
names that occur in its two source texts, and never the project's forbidden words."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "pipeline"))
from summarize import gate  # noqa: E402

SOURCE = ("§ 12. В чл. 5, ал. 2 думите „30 дни“ се заменят с „60 дни“.\n"
          "§ 12. В чл. 5, ал. 2 думите „30 дни“ се заменят с „90 дни“, а срокът тече от 1 януари 2027 г. "
          "В Закона за хазарта се създава т. 3. Общо 10 346,7 хил. лв.")


def test_faithful_summary_passes():
    s = "Комисията удължава срока по чл. 5, ал. 2 от 30 на 90 дни, считано от 1 януари 2027 г."
    assert gate(s, SOURCE) == []


def test_invented_number_is_rejected():
    assert any("number 120" in r for r in gate("Срокът става 120 дни.", SOURCE))


def test_invented_month_is_rejected():
    assert any("month февруари" in r for r in gate("Срокът тече от 1 февруари 2027 г.", SOURCE))


def test_wrong_article_is_rejected():
    assert any("чл. 7" in r for r in gate("Променя се чл. 7.", SOURCE))


def test_law_not_in_source_is_rejected():
    assert any("law" in r for r in gate("Изменя се и Законът за туризма.", SOURCE))


def test_law_in_source_passes_in_another_case_form():
    assert gate("Създава се т. 3 в Закон за хазарта.", SOURCE) == []


def test_number_with_thousand_separator_in_source():
    assert gate("Сумата е 10346,7 хил. лв.", SOURCE) == []


def test_forbidden_word_is_rejected():
    assert any("forbidden" in r for r in gate("Това е нарушение на правилата.", SOURCE))


def test_too_long_is_rejected():
    s = "Срокът е 30 дни. " * 5
    assert any("1-2 sentences" in r for r in gate(s, SOURCE))


def test_empty_is_rejected():
    assert gate("  ", SOURCE) == ["empty summary"]


# --- real cases from the first OpenAI run (52-602-01-60, 28 Nov 2026), wrongly rejected by the first gate ---

def test_abbreviations_do_not_end_sentences():
    # § 22: one sentence; "ал. 4", "чл. 92", "ал. 5" must not count as sentence ends
    src = ("§ 22. В чл. 92 ал. 4 се отменя.\n§ 21. В чл. 92 се правят следните изменения: 1. Алинея 4 се отменя. "
           "2. В ал. 5 и 7 думите „и 4“ се заличават. 3. В ал. 8 думите „ал. 3-5“ се заменят с „ал. 3 и 5“. "
           "4. В ал. 10 думите „и 4“ се заличават.")
    s = ("Освен отмяната на ал. 4 в чл. 92, комисията предлага да се заличат препратките към нея в ал. 5, 7 и 10 "
         "и да се промени препратката в ал. 8.")
    assert gate(s, src) == []


def test_reference_written_in_words_in_the_source():
    # § 37: the source says "Алинея 3", the summary "ал. 3"
    src = ("§ 37. В чл. 117а се правят следните изменения: 1. Алинея 3 се отменя. 2. Алинея 4 се изменя така: …\n"
           "§ 36. В чл. 117а се правят следните изменения: 1. Алинея 3 се отменя. 3. В ал. 5 думите „ал. 1-4“ "
           "се заменят с „ал. 1, 2 и 4“.")
    s = "Комисията запазва предложените промени в ал. 3 и 4 и добавя промяна в ал. 5: „ал. 1-4“ се заменя с „ал. 1, 2 и 4“."
    assert gate(s, src) == []


def test_numbers_inside_a_range_in_the_source():
    # § 42: the source says "Алинеи 5 - 9 се отменят", the summary spells out 7, 8 and 9
    src = ("§ 42. В чл. 123 се правят следните изменения: 1. Алинеи 5 и 6 се отменят. 2. В ал. 10 думите „50 000 лв.“ "
           "се заменят с „25 000 евро“.\n§ 41. В чл. 123 се правят следните изменения: 1. Алинеи 5 - 9 се отменят. "
           "2. В ал. 10 думите „50 000 лв.“ се заменят с „25 000 евро“.")
    s = ("Комисията предлага да се отменят и алинеи 7, 8 и 9 в допълнение към алинеи 5 и 6. "
         "Замяната на „50 000 лв.“ с „25 000 евро“ остава непроменена.")
    assert gate(s, src) == []


def test_number_outside_any_range_is_still_rejected():
    src = "1. Алинеи 5 - 9 се отменят."
    assert any("number 12" in r for r in gate("Отменят се алинеи 5 до 12.", src))


def test_quote_must_be_verbatim():
    assert gate("Срокът по ал. 2 става „60 дни“.", SOURCE) == []
    assert any("quote not in the source" in r for r in gate("Срокът става „шестдесет дни“.", SOURCE))


def test_speculation_is_rejected():
    assert any("speculation" in r for r in gate("Вероятно срокът става 90 дни.", SOURCE))


def test_verbatim_helper():
    from summarize import verbatim
    assert verbatim("думите „30 дни“ се заменят с „90 дни“", SOURCE)
    assert verbatim("ДУМИТЕ \"30 ДНИ\"  се заменят", SOURCE)      # case, quote style and spacing do not matter
    assert not verbatim("думите „30 дни“ се заличават", SOURCE)


# --- reject unless proven (prompt v5): verdict() ---

def _unit(other_laws, bill="", committee=""):
    return {"otherLaws": other_laws, "billText": bill, "committeeText": committee}

NEW_PAR = "§ 102. В Кодекса за социално осигуряване в чл. 123а, ал. 2, т. 5 думите „16 или 24“ се заменят с „16 или 28“."


def test_other_law_accepted_only_when_certain_and_quoted_from_committee_text():
    from summarize import verdict
    u = _unit(["Кодекс за социално осигуряване"], committee=NEW_PAR)
    ok = {"amends_other_law": "yes", "certain": True, "evidence": "думите „16 или 24“ се заменят с „16 или 28“"}
    assert verdict(ok, u, NEW_PAR)[0] is True
    assert verdict({**ok, "certain": False}, u, NEW_PAR)[0] is False             # not sure -> rejected
    assert verdict({**ok, "amends_other_law": "no"}, u, NEW_PAR)[0] is False     # AI says no -> rejected
    assert verdict({**ok, "evidence": "думите „16 или 30“"}, u, NEW_PAR)[0] is False   # quote not verbatim -> rejected


def test_other_law_quote_only_in_the_bill_text_is_not_proof():
    from summarize import verdict
    u = _unit(["Закон за водите"], bill="§ 5. В Закона за водите думите „5 дни“ се заменят.", committee="§ 5. Текстът остава.")
    out = {"amends_other_law": "yes", "certain": True, "evidence": "думите „5 дни“ се заменят"}
    assert verdict(out, u, u["billText"] + u["committeeText"])[0] is False


def test_own_law_change_accepted_only_when_substantive_certain_and_verbatim():
    from summarize import verdict
    u = _unit([], bill="§ 2. … мощност 250 kW.", committee="§ 2. … нови или употребявани леки автомобили …")
    src = u["billText"] + "\n" + u["committeeText"]
    ok = {"change_type": "substantive", "certain": True, "evidence": "нови или употребявани леки автомобили"}
    assert verdict(ok, u, src)[0] is True
    assert verdict({**ok, "change_type": "editorial"}, u, src)[0] is False
    assert verdict({**ok, "certain": False}, u, src)[0] is False


def test_real_sentence_count():
    s = "Първо изречение за ал. 3. Второ изречение за чл. 5. Трето. Четвърто."
    assert any("1-2 sentences" in r for r in gate(s, "ал. 3 чл. 5"))


def test_stitched_quote_counts_only_if_every_piece_is_verbatim():
    # prompt v6 answers with pieces joined by "…" (52-602-01-13 new § 102)
    from summarize import verbatim_parts
    ok = "„В Кодекса за социално осигуряване“ … „в чл. 123а, ал. 2, т. 5 думите „16 или 24“ се заменят с „16 или 28“.“"
    assert verbatim_parts(ok, NEW_PAR)
    assert not verbatim_parts("„В Кодекса за социално осигуряване“ … „думите „16 или 30“ се заменят“", NEW_PAR)
    assert not verbatim_parts("„В Кодекса“ … „за социално“", NEW_PAR)   # no real sentence among the pieces
