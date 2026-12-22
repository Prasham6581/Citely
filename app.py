"""Keep note text in the browser and send it only to this loopback server."""
import base64
from io import BytesIO
from pathlib import Path
from search import Index
from server import run

SAMPLE = Path(__file__).with_name("sample.txt")


def read_pdf(raw):
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ValueError("For PDF support follow the README setup, or paste text instead.") from None
    try:
        pdf = PdfReader(BytesIO(raw))
        if pdf.is_encrypted or len(pdf.pages) > 120:
            raise ValueError
        return [page.extract_text() or "" for page in pdf.pages]
    except Exception:
        raise ValueError("Use an unlocked, text-based PDF of at most 120 pages.") from None


def check(pages):
    if not isinstance(pages, list) or len(pages) > 120 or not all(isinstance(p, str) for p in pages):
        raise ValueError("Provide up to 120 text pages.")
    if sum(map(len, pages)) > 600000:
        raise ValueError("Try a shorter document, up to 600,000 characters.")
    if not any(p.strip() for p in pages):
        raise ValueError("No selectable text found. For scans, first convert to text with OCR.")
    return pages


def api(route, data):
    if route == "/api/sample":
        return {"pages": check(SAMPLE.read_text(encoding="utf-8").split("\n---\n"))}
    if route == "/api/pdf":
        raw = base64.b64decode(data["file"], validate=True)
        if not raw.startswith(b"%PDF-") or len(raw) > 8_000_000:
            raise ValueError("Choose a PDF up to 8 MB.")
        return {"pages": check(read_pdf(raw))}
    if route == "/api/search":
        pages = check(data["pages"])
        query = data["query"]
        if not isinstance(query, str) or not 1 <= len(query.strip()) <= 250:
            raise ValueError("Enter a question of up to 250 characters.")
        return {"hits": Index(pages).rank(query)}
    raise ValueError("Unknown request.")


if __name__ == "__main__":
    run(8766, api)
