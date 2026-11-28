
import io
from pathlib import Path

import pymupdf
import pytesseract
from PIL import Image
from docx import Document


# Tesseract executable configuration
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


SUPPORTED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
    ".png",
    ".jpg",
    ".jpeg",
}


def extract_from_image(image_bytes: bytes) -> str:
    """Extract text from an image using Tesseract OCR."""

    image = Image.open(io.BytesIO(image_bytes))
    return pytesseract.image_to_string(image).strip()


def extract_from_pdf(file_bytes: bytes) -> list[dict]:
    """Extract text from normal and scanned PDF pages."""

    results = []

    with pymupdf.open(stream=file_bytes, filetype="pdf") as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text().strip()

            # Use OCR when the page has no extractable text.
            if not text:
                pixmap = page.get_pixmap(dpi=200)
                image = Image.open(
                    io.BytesIO(pixmap.tobytes("png"))
                )
                text = pytesseract.image_to_string(image).strip()

            if text:
                results.append({
                    "page": page_number,
                    "text": text
                })

    return results


def extract_from_docx(file_bytes: bytes) -> str:
    """Extract paragraphs and table content from DOCX."""

    document = Document(io.BytesIO(file_bytes))
    content = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            content.append(paragraph.text)

    for table in document.tables:
        for row in table.rows:
            content.append(
                " | ".join(cell.text for cell in row.cells)
            )

    return "\n".join(content).strip()


def extract_document(
    filename: str,
    file_bytes: bytes
) -> list[dict]:
    """Extract document content based on its extension."""

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file format.")

    if extension == ".pdf":
        return extract_from_pdf(file_bytes)

    if extension == ".docx":
        text = extract_from_docx(file_bytes)

    elif extension == ".txt":
        text = file_bytes.decode("utf-8-sig")

    else:
        text = extract_from_image(file_bytes)

    if not text.strip():
        raise ValueError("No readable text found in document.")

    return [{
        "page": 1,
        "text": text
    }]
