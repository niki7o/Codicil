"""OCR of scanned bill PDFs with Gemini (at ingestion only; never at demo time).

Which PDFs: by default the bill texts that exist ONLY as PDF (no .docx/.rtf in file_list), i.e. the bills
extract.py cannot read. Output, per PDF:
  data/ocr/{name}.txt    the transcription, with "=== стр. N ===" page markers
  data/ocr/{name}.json   provenance: source="ocr", model, PDF file and SHA-256, pages, chunks, time
The text is machine-read: show it only with the label "прочетено автоматично от сканиран документ —
провери в оригинала" and a link to the PDF. Numbers and law names from OCR are confirmed against the
committee report text once it exists (see .claude/skills/ai-summary-gate). Cached: a PDF is sent once.

API (Gemini Interactions API, as documented at aistudio.google.com/docs/document-processing and /docs/files):
  POST {OCR_BASE_URL}/interactions  {"model", "input": [{"type":"document", ...}, {"type":"text", ...}]}
  PDFs over INLINE_MAX are uploaded once through the Files API (kept 48 h) and referenced by uri.
Configuration (untracked .env in the repo root, see README "OCR setup"): OCR_API_KEY, OCR_MODEL, optional OCR_BASE_URL.

Usage:
  python3 pipeline/ocr.py --dry-run                  # list what would be sent, estimate pages; no API calls
  python3 pipeline/ocr.py --assembly 52 --limit 1    # OCR one 52nd-Assembly bill
  python3 pipeline/ocr.py --files 52-602-01-11.pdf   # specific files from data/raw/files
"""
import argparse, base64, datetime, glob, hashlib, json, os, re, sys, time, urllib.request, urllib.error

BASE = os.path.join(os.path.dirname(__file__), "..")
RAW = os.path.join(BASE, "data", "raw")
OUT = os.path.join(BASE, "data", "ocr")
PROMPT_VERSION = "ocr-v1"
INLINE_MAX = 15_000_000      # bytes; larger PDFs go through the Files API (base64 adds ~33 % to a request)
PAGES_PER_CALL = 15          # transcribe long documents in page ranges so one answer never gets cut off
# Free tier (28 Nov 2026): the models are "Free of charge", but per-model RPM/TPM/RPD limits are not published
# (they are shown in AI Studio, aistudio.google.com/rate-limit); daily quotas reset at midnight Pacific time
# (10:00 in Bulgaria). Free-tier content is "used to improve our products": send only public documents.
# So: a slow default pace (OCR_MIN_GAP), and the run stops cleanly when the quota is exhausted.
MIN_GAP = float(os.environ.get("OCR_MIN_GAP", "8"))   # seconds between API calls
# Paid-tier prices for gemini-3.5-flash-lite, USD per 1M tokens (pricing page, Standard tab, 28 Nov 2026):
# input $0.30 (text/image), output $2.50 (incl. thinking). Override with OCR_PRICE_IN / OCR_PRICE_OUT for
# another model. Used only for the --max-usd cap; the real bill is in Google AI Studio.
PRICE_IN = float(os.environ.get("OCR_PRICE_IN", "0.30"))
PRICE_OUT = float(os.environ.get("OCR_PRICE_OUT", "2.50"))

def cost(tokens_in, tokens_out):
    return tokens_in / 1e6 * PRICE_IN + tokens_out / 1e6 * PRICE_OUT
API_REVISION = "2026-05-20"  # "Api-Revision" header from the documented example

PROMPT = ("Транскрибирай дословно страници {a}–{b} от този сканиран документ на български език. "
          "Не поправяй, не съкращавай, не превеждай и не обобщавай; запази номерата на параграфите (§), членовете, "
          "числата, датите и пунктуацията точно както са на страницата. Нечетим текст отбележи като [нечетимо]. "
          "Преди всяка страница напиши ред „=== стр. N ===“ с номера на страницата. "
          "Върни само текста, без коментари. Ако документът има по-малко страници, спри на последната.")

def load_env():
    """Read KEY=VALUE lines from the repo's .env without printing them; real env variables win."""
    p = os.path.join(BASE, ".env")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

def pdf_pages(path):
    # rough page count from the PDF structure (good enough to plan page ranges)
    return max(1, len(re.findall(rb"/Type\s*/Page(?!s)", open(path, "rb").read())))

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""): h.update(chunk)
    return h.hexdigest()

class QuotaExceeded(Exception):
    """HTTP 429 that persists after waiting: the free-tier per-minute or per-day quota is used up."""

def save(path, data):
    tmp = path + ".part"
    with open(tmp, "w", encoding="utf-8") as fh: fh.write(data)
    os.replace(tmp, path)

class Gemini:
    def __init__(self):
        self.key = os.environ.get("OCR_API_KEY")
        self.model = os.environ.get("OCR_MODEL")
        self.base = os.environ.get("OCR_BASE_URL", "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
        if not self.key or not self.model:
            sys.exit("Set OCR_API_KEY and OCR_MODEL in .env (see README, 'OCR setup'). Nothing was sent.")
        self._last = 0.0
        self.tokens_in = self.tokens_out = 0

    def _req(self, url, body=None, headers=None, method="POST"):
        w = MIN_GAP - (time.time() - self._last)
        if w > 0: time.sleep(w)
        self._last = time.time()
        h = {"x-goog-api-key": self.key, "Api-Revision": API_REVISION}
        h.update(headers or {})
        req = urllib.request.Request(url, data=body, headers=h, method=method)
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=600) as r:
                    return r.read(), dict(r.headers)
            except urllib.error.HTTPError as e:
                msg = e.read()[:300].decode("utf-8", "replace")
                if e.code == 429:
                    # per-minute limit: wait a full minute, twice; still 429 -> daily quota, stop the run
                    if attempt < 2:
                        print(f"  rate limited (429), waiting 65 s …", flush=True); time.sleep(65); continue
                    raise QuotaExceeded(msg) from None
                if e.code in (500, 502, 503) and attempt < 2:
                    time.sleep(10 * (attempt + 1)); continue
                raise RuntimeError(f"HTTP {e.code}: {msg}") from None
            except urllib.error.URLError as e:
                if attempt < 2: time.sleep(10 * (attempt + 1)); continue
                raise RuntimeError(f"network: {e.reason}") from None

    def upload(self, path):
        """Files API, resumable upload: start -> x-goog-upload-url -> upload+finalize. Returns the file uri."""
        n = os.path.getsize(path)
        _, h = self._req(self.base.replace("/v1beta", "/upload/v1beta") + "/files",
                         json.dumps({"file": {"display_name": os.path.basename(path)}}).encode(),
                         {"X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
                          "X-Goog-Upload-Header-Content-Length": str(n),
                          "X-Goog-Upload-Header-Content-Type": "application/pdf", "Content-Type": "application/json"})
        url = {k.lower(): v for k, v in h.items()}.get("x-goog-upload-url")
        if not url: raise RuntimeError("upload: no x-goog-upload-url header in the response")
        body, _ = self._req(url, open(path, "rb").read(),
                            {"Content-Length": str(n), "X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"})
        return json.loads(body)["file"]["uri"]

    def transcribe(self, doc, a, b):
        body = json.dumps({"model": self.model, "input": [doc, {"type": "text", "text": PROMPT.format(a=a, b=b)}]}).encode()
        raw, _ = self._req(f"{self.base}/interactions", body, {"Content-Type": "application/json"})
        d = json.loads(raw)
        self.last_response = d            # kept so an empty answer can be inspected
        u = d.get("usage") or {}
        self.tokens_in += u.get("total_input_tokens") or 0
        self.tokens_out += u.get("total_output_tokens") or 0
        return extract_text(d)

def extract_text(d):
    """Text of a Gemini answer. Observed with Api-Revision 2026-05-20 (28 Nov 2026): steps[] items with
    type "model_output" hold content[] parts with "text" ("thought" steps carry no text). The docs page
    shows outputs[] items with type "text"; both shapes, nested parts and output_text are accepted."""
    texts = []
    for o in (d.get("steps") or []) + (d.get("outputs") or []):
        if isinstance(o, dict) and o.get("type") in ("thought", "reasoning"): continue
        if not isinstance(o, dict): continue
        if o.get("type") in ("text", "output_text") and isinstance(o.get("text"), str): texts.append(o["text"])
        for part in o.get("content") or o.get("parts") or []:
            if isinstance(part, dict) and isinstance(part.get("text"), str): texts.append(part["text"])
    if not texts and isinstance(d.get("output_text"), str): texts.append(d["output_text"])
    return "\n".join(t for t in texts if t).strip()

def pdf_only_bills(assembly=None):
    """Bill text files that exist only as PDF, newest assembly first."""
    out = []
    for f in glob.glob(f"{RAW}/bill/*.json"):
        d = json.load(open(f)); sign = d.get("L_Act_sign") or ""
        names = [x.get("FILENAME", "") for x in d.get("file_list") or []]
        if not names or {os.path.splitext(n)[1].lower() for n in names} - {".pdf"}: continue
        ns = str(d.get("A_ns_folder") or sign.split("-")[0])
        if assembly and ns != assembly: continue
        for n in names:
            if os.path.exists(f"{RAW}/files/{n}"): out.append((ns, sign, n))
    return sorted(out, key=lambda x: (-int(x[0]) if x[0].isdigit() else 0, x[1]))

def main():
    ap = argparse.ArgumentParser(description="OCR scanned bill PDFs with Gemini")
    ap.add_argument("--assembly", help="only this National Assembly, e.g. 52")
    ap.add_argument("--files", nargs="*", help="specific PDF names in data/raw/files")
    ap.add_argument("--list", help="text file with PDF names, one per line (names may contain spaces)")
    ap.add_argument("--limit", type=int, help="at most N PDFs this run")
    ap.add_argument("--dry-run", action="store_true", help="list what would be sent; no API calls")
    ap.add_argument("--max-usd", type=float, help="stop before the estimated spend of this run passes this amount")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if args.list:
        args.files = (args.files or []) + [l.strip() for l in open(args.list, encoding="utf-8") if l.strip()]

    if args.files:
        # look up each named PDF's bill and assembly folder, so the record carries its sign and source link
        owner = {}
        for f in glob.glob(f"{RAW}/bill/*.json"):
            d = json.load(open(f)); sign = d.get("L_Act_sign") or ""
            for x in d.get("file_list") or []:
                owner[x.get("FILENAME", "")] = (str(d.get("A_ns_folder") or sign.split("-")[0]), sign)
        todo = [(*owner.get(n, ("?", "")), n) for n in args.files]
    else:
        todo = pdf_only_bills(args.assembly)
    # skip PDFs already read, and PDFs Gemini refused before (.refused.json); --files forces a retry of a refusal
    todo = [t for t in todo if not os.path.exists(os.path.join(OUT, os.path.splitext(t[2])[0] + ".json"))
            and (args.files or not os.path.exists(os.path.join(OUT, os.path.splitext(t[2])[0] + ".refused.json")))]
    if args.limit: todo = todo[: args.limit]
    pages = {t[2]: pdf_pages(f"{RAW}/files/{t[2]}") for t in todo}
    print(f"{len(todo)} PDFs to OCR, ~{sum(pages.values())} pages, "
          f"{round(sum(os.path.getsize(f'{RAW}/files/{t[2]}') for t in todo) / 1e6)} MB", flush=True)
    if args.dry_run:
        for ns, sign, n in todo[:20]: print(f"  {sign or n}: {n}, ~{pages[n]} pages")
        if len(todo) > 20: print(f"  … and {len(todo) - 20} more")
        return

    load_env(); g = Gemini()
    done = 0
    for i, (ns, sign, n) in enumerate(todo, 1):
        path = f"{RAW}/files/{n}"; base = os.path.splitext(n)[0]; total = pages[n]
        if args.max_usd is not None:
            # estimate this document before sending it (~560 in / ~570 out tokens per page, measured;
            # every 15-page call re-sends the whole PDF) and stop if it would pass the cap
            calls = -(-total // PAGES_PER_CALL)
            est = cost(total * 560 * calls, total * 570)
            spent = cost(g.tokens_in, g.tokens_out)
            if spent + est > args.max_usd:
                print(f"STOP: spending cap ${args.max_usd:.2f} - spent ~${spent:.2f}, next PDF {n} (~{total} pages) "
                      f"would add ~${est:.2f}. {done} PDFs done this run.", flush=True)
                break
        t_in, t_out = g.tokens_in, g.tokens_out
        try:
            if os.path.getsize(path) <= INLINE_MAX:
                doc = {"type": "document", "data": base64.b64encode(open(path, "rb").read()).decode(), "mime_type": "application/pdf"}
            else:
                doc = {"type": "document", "uri": g.upload(path), "mime_type": "application/pdf"}
            parts, chunks = [], 0
            for a in range(1, total + 1, PAGES_PER_CALL):
                b = min(total, a + PAGES_PER_CALL - 1)
                parts.append(g.transcribe(doc, a, b)); chunks += 1
                print(f"  {n}: pages {a}–{b} done", flush=True)
            text = "\n".join(p for p in parts if p)
        except QuotaExceeded:
            # free-tier quota used up: stop instead of failing every remaining PDF; nothing partial is saved
            print(f"STOP: Gemini quota exhausted at {n} (HTTP 429 after waiting). {done} PDFs done this run. "
                  f"Run the same command later (daily quotas reset at midnight Pacific, 10:00 Bulgarian time).", flush=True)
            break
        except RuntimeError as e:
            print(f"ERR {n}: {e}", flush=True)
            if '"recitation"' in str(e):
                # Gemini refuses this document every time (its filter against reproducing published text):
                # remember it so later runs (e.g. the daily job) do not pay for the same refusal again
                save(os.path.join(OUT, base + ".refused.json"), json.dumps({
                    "pdf": n, "bill": sign or None, "reason": "recitation", "model": g.model,
                    "when": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}, ensure_ascii=False))
            continue
        if not text.strip():
            # never cache an empty result (a rerun must try again); keep the raw answer for inspection
            dbg = os.path.join(OUT, base + ".empty-response.json")
            save(dbg, json.dumps(getattr(g, "last_response", {}), ensure_ascii=False, indent=1)[:200_000])
            print(f"ERR {n}: the model returned no text; raw response saved to {os.path.relpath(dbg, BASE)}", flush=True)
            continue
        save(os.path.join(OUT, base + ".txt"), text)
        save(os.path.join(OUT, base + ".json"), json.dumps({
            "source": "ocr", "label": "прочетено автоматично от сканиран документ — провери в оригинала",
            "bill": sign or None, "pdf": n, "pdf_url": f"https://www.parliament.bg/bills/{ns}/{n}" if ns != "?" else None,
            "pdf_sha256": sha256(path), "pages_estimated": total, "calls": chunks, "chars": len(text),
            "model": g.model, "prompt": PROMPT_VERSION, "api": "interactions " + API_REVISION,
            "tokens_in": g.tokens_in - t_in, "tokens_out": g.tokens_out - t_out,
            "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}, ensure_ascii=False, indent=1))
        done += 1
        print(f"[{i}/{len(todo)}] {sign or n}: {len(text)} characters, {g.tokens_in - t_in}+{g.tokens_out - t_out} tokens, "
              f"run total ~${cost(g.tokens_in, g.tokens_out):.2f} -> data/ocr/{base}.txt", flush=True)
    print(f"this run: {done} PDFs, {g.tokens_in} input + {g.tokens_out} output tokens, "
          f"~${cost(g.tokens_in, g.tokens_out):.2f} at ${PRICE_IN}/${PRICE_OUT} per 1M", flush=True)

if __name__ == "__main__":
    main()
