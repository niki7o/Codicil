"""One shared text normalizer, used ONLY to decide whether two texts are the same. The page always shows the
original text; the normalized form is never displayed and never quoted.

Steps (ready-made libraries first, our own rules only where none exists):
  1. unicodedata NFKC (stdlib)       non-breaking spaces, compatibility characters
  2. ftfy.fix_text                    broken characters, curly quotes -> straight
  3. soft hyphens and "¬" removed     (OCR / line-end hyphenation: "процесуа¬лен")
  4. bg_text_normalizer.normalize_text  Bulgarian numbers, dates, currency and abbreviations to words:
                                      "3" = "три", "500 лв." = "петстотин лева", "чл." = "член", "10 346,7" one number
  5. lower case
  6. law-name case forms              "Закона" / "Законът" -> "закон", "Кодекса" / "Кодексът" -> "кодекс"
  7. punctuation removed, spacing collapsed
So "в срок до 3 месеца" == "в срок до три месеца", but "3 месеца" != "6 месеца".
Pinned versions: requirements.txt.
"""
import re
import unicodedata
from functools import lru_cache

import ftfy
from bg_text_normalizer import normalize_text as _bg

_LEAD_NUM = re.compile(r"^\s*[„\"“]?\s*(?:§|чл\.|член)\s*\d+[а-яa-z]?\s*\.\s*", re.I)
_LAW_FORMS = [(re.compile(r"\bзакона\b|\bзаконът\b"), "закон"), (re.compile(r"\bкодекса\b|\bкодексът\b"), "кодекс")]


def _clean(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = ftfy.fix_text(s, uncurl_quotes=True)
    return s.replace("­", "").replace("¬", "").replace("„", '"').replace("“", '"').replace("”", '"')


def _finish(s):
    s = s.lower()
    for rx, to in _LAW_FORMS:
        s = rx.sub(to, s)
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


@lru_cache(maxsize=200_000)
def norm(text, drop_paragraph_number=False):
    """Normalized form of a line or paragraph. drop_paragraph_number: ignore a leading "§ 50." / "Чл. 7." so that
    renumbering between the readings does not count as a change."""
    s = _clean(text)
    if drop_paragraph_number:
        s = _LEAD_NUM.sub("", s)
    try:
        s = _bg(s)
    except Exception:          # the normalizer can fail on unusual input: compare without it rather than crash
        pass
    return _finish(s)


@lru_cache(maxsize=200_000)
def norm_word(word):
    """Normalized form of one word, for word-level marking ("3" and "три" -> same)."""
    return norm(word)


def same(a, b, drop_paragraph_number=True):
    return norm(a, drop_paragraph_number) == norm(b, drop_paragraph_number)


# a number with thousand separators ("10 346,7", "1 127 159,0") is one token, everything else splits on spaces
TOKEN = re.compile(r"\d{1,3}(?:[ \u00a0]\d{3})+(?:,\d+)?(?=[\s.,;:)“”\"]|$)|\S+")


def word_segments(a, b):
    """Word-level comparison of two ORIGINAL lines on normalized words. Returns (left, right): lists of
    [text, changed] runs in the original spelling, ready to display."""
    import difflib
    wa, wb = TOKEN.findall(a), TOKEN.findall(b)     # "10 346,7" stays one token
    ka = [norm_word(w) for w in wa]; kb = [norm_word(w) for w in wb]
    sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
    left, right = [], []
    def add(side, words, changed):
        if not words: return
        if side and side[-1][1] == changed: side[-1][0] += " " + " ".join(words)
        else: side.append([" ".join(words), changed])
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        add(left, wa[i1:i2], op != "equal"); add(right, wb[j1:j2], op != "equal")
    return left, right
