import json
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
from finalize import _units, full_quote, only_rounding, rounded_numbers  # noqa: E402
from lawnames import canon  # noqa: E402


def ch(left, right, minor=False):
    return {"t": "ch", "l": left, "r": right, "minor": minor}


class LawNames(unittest.TestCase):
    def test_grammatical_forms_are_one_law(self):
        for name in ("Закона за кредитните институции", "Законът за кредитните институции", "Закон  за кредитните институции."):
            self.assertEqual(canon(name), "Закон за кредитните институции")
        self.assertEqual(canon("Кодекса за социално осигуряване"), "Кодекс за социално осигуряване")

    def test_new_law_is_not_named_as_a_bill(self):
        self.assertEqual(canon("Законопроект за държавния бюджет на Република България за 2026 г."),
                         "Закон за държавния бюджет на Република България за 2026 г.")

    def test_year_keeps_its_dot(self):
        self.assertEqual(canon("Закон за държавния бюджет на Република България за 2025 г"),
                         "Закон за държавния бюджет на Република България за 2025 г.")

    def test_different_laws_stay_different(self):
        self.assertNotEqual(canon("Закон за горите"), canon("Закон за водите"))
        self.assertNotEqual(canon("Закон за бюджета за 2025 г."), canon("Закон за бюджета за 2026 г."))

    def test_confirmed_spellings(self):
        self.assertEqual(canon("Закона за здравото осигуряване"), "Закон за здравното осигуряване")

    def test_built_data_has_one_name_per_law(self):
        for path in ("data/out/signals.json", "web/public/data/signals.json"):
            data = json.load(open(os.path.join(ROOT, path), encoding="utf-8"))
            names = {l for s in data["signals"] for l in s["laws"]}
            self.assertEqual(names, {canon(n) for n in names}, path)
            self.assertEqual(names, {x["law"] for x in data["laws"]}, path)


class Rounding(unittest.TestCase):
    def test_rounded_fines_are_not_a_flag(self):
        self.assertTrue(only_rounding([ch("1. В ал. 1 думите „от 100 лв. до 1000 лв.“ се заменят с „от 51,13 евро до 511,29 евро.",
                                          "1. В ал. 1 думите „от 100 до 1000 лв.“ се заменят с „от 51 до 511 евро“.")]))

    def test_drafting_style_next_to_rounding_is_still_rounding(self):
        self.assertTrue(only_rounding([ch("1. В ал. 1 в основния текст думите „до 500 лв.“ се заменят с „до 255,65 евро“.",
                                          "1. В ал. 1 в текстa преди т. 1 думите „500 лева“ се заменят с „256 евро“.")]))

    def test_rounding_with_a_real_edit_is_not_dropped(self):
        rows = [ch("думите „600 000 лв.“ се заменят с „306 775,13 евро“", "думите „600 000 лв.“ се заменят навсякъде с „306 775 евро“")]
        self.assertFalse(only_rounding(rows))
        self.assertTrue(rounded_numbers(rows))

    def test_built_data_has_no_rounding_only_number_signal_and_no_cut_law_quote(self):
        data = json.load(open(os.path.join(ROOT, "data/out/signals.json"), encoding="utf-8"))
        cache = {}
        for s in data["signals"]:
            if s["type"] == "numbers":
                self.assertFalse(rounded_numbers(_units(s, cache)), f"{s['bill']} {s['label']}")
            if s["type"] == "law":
                self.assertFalse(str(s["quote"]).rstrip().endswith(":"), f"{s['bill']} {s['label']}")

    def test_no_card_text_talks_about_rounding(self):
        for path in ("data/out/signals.json", "web/public/data/signals.json"):
            for s in json.load(open(os.path.join(ROOT, path), encoding="utf-8"))["signals"]:
                self.assertNotIn("закръгл", (s.get("what") or "").lower(), f"{path} {s['bill']} {s['label']}")

    def test_a_real_change_stays(self):
        self.assertFalse(only_rounding([ch("думите „51,13 евро“", "думите „53 евро“")]))
        self.assertFalse(only_rounding([ch("срок 14 дни", "срок 15 дни")]))

    def test_a_changed_reference_next_to_rounding_stays(self):
        self.assertFalse(only_rounding([ch("по чл. 59 - 67 се налага глоба от 51,13 евро", "по чл. 59 - 67а се налага глоба от 51 евро")]))

    def test_changed_words_or_added_lines_stay(self):
        self.assertFalse(only_rounding([ch("глоба от 51,13 евро", "имуществена санкция от 51 евро")]))
        self.assertFalse(only_rounding([ch("от 51,13 евро", "от 51 евро"), {"t": "ins", "r": "нов ред"}]))


class Quotes(unittest.TestCase):
    def test_quote_reaches_the_change(self):
        rows = [{"t": "ins", "r": "§ 1. В Закона за горите (обн., ДВ, бр. 19 от 2011 г.) се правят следните изменения:"},
                {"t": "ins", "r": "1. В чл. 5 ал. 2 се изменя така:"}, {"t": "ins", "r": "„(2) Нов текст.“"}]
        self.assertEqual(full_quote(rows), "§ 1. В Закона за горите (обн., ДВ …) се правят следните изменения: "
                                           "1. В чл. 5 ал. 2 се изменя така: „(2) Нов текст.“")

    def test_no_change_in_rows(self):
        self.assertIsNone(full_quote([{"t": "ins", "r": "В Закона се правят следните изменения:"}]))


if __name__ == "__main__":
    unittest.main()
