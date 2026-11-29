from io import BytesIO
from pypdf import PdfReader


def extract_pdf_text(pdf_bytes: bytes) -> str:
    """Extract selectable text from every page of an uploaded PDF."""
    reader = PdfReader(BytesIO(pdf_bytes))
    page_text = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            page_text.append(f"[Page {page_number}]\n{text}")
    combined = "\n\n".join(page_text).strip()
    if not combined:
        raise ValueError(
            "No selectable text was found. This PDF may be scanned; OCR is not included."
        )
    return combined
