from io import BytesIO
from pypdf import PdfReader


def extract_pdf_text(pdf_bytes: bytes) -> tuple[str, int]:
    """Extract PDF text and return total page count."""

    reader = PdfReader(BytesIO(pdf_bytes))

    # 1. Count total PDF pages
    total_pages = len(reader.pages)

    # 2. Extract text from every page
    page_text = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            page_text.append(f"[Page {page_number}]\n{text}")

    # 3. Combine all extracted text
    combined = "\n\n".join(page_text).strip()

    # 4. Check whether PDF contains selectable text
    if not combined:
        raise ValueError(
            "No selectable text was found. "
            "This PDF may be scanned; OCR is not included."
        )

    # 5. Return both values
    return combined, total_pages