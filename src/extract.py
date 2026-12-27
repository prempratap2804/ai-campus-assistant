import json
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
reader = PdfReader(ROOT / "data/syllabus.pdf")
pages = [{"page": i + 1, "text": p.extract_text() or ""} for i, p in enumerate(reader.pages)]
(ROOT / "data/pages.json").write_text(json.dumps(pages, ensure_ascii=False), encoding="utf-8")
print(f"Extracted {len(pages)} PDF pages.")
