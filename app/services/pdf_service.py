from pypdf import PdfReader
from pathlib import Path


def extract_text_from_pdf(file_path: str) -> str:
    """Extract readable text from a PDF file."""

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError("PDF file not found")

    if path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported")

    reader = PdfReader(str(path))

    if reader.is_encrypted:
        raise ValueError("Encrypted files are not allowed")

    extracted_pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text()

        # Important: this block must be inside the loop
        if page_text and page_text.strip():
            extracted_pages.append(
                f"[Page {page_number}]\n{page_text.strip()}"
            )

    full_text = "\n\n".join(extracted_pages)

    if not full_text:
        raise ValueError(
            "No extractable text found. The PDF may be scanned."
        )

    return full_text