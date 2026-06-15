from pathlib import Path

from pypdf import PdfReader


def extract_pdf_text(file_path: Path) -> list[dict]:
    reader = PdfReader(str(file_path))
    pages: list[dict] = []

    for index, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append({"page": index, "text": text})

    return pages
