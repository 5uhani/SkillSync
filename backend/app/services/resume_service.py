import os
import io
import re
from pypdf import PdfReader
import docx

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB limit


def is_allowed_file(filename: str) -> bool:
    if not filename or "." not in filename:
        return False
    ext = os.path.splitext(filename)[1].lower()
    return ext in ALLOWED_EXTENSIONS


def clean_text(text: str) -> str:
    """Normalizes whitespaces, removes control characters, and cleans text."""
    if not text:
        return ""
    # Remove null bytes and non-printable characters
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', ' ', text)
    # Normalize multiple whitespace characters
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def extract_text_from_pdf(file_stream) -> str:
    """Extracts all readable text from a PDF stream or bytes."""
    reader = PdfReader(file_stream)
    text_parts = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_parts.append(page_text)
    return clean_text("\n".join(text_parts))


def extract_text_from_docx(file_stream) -> str:
    """Extracts all readable text from a DOCX stream or bytes."""
    doc = docx.Document(file_stream)
    text_parts = []
    for paragraph in doc.paragraphs:
        if paragraph.text:
            text_parts.append(paragraph.text)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text:
                    text_parts.append(cell.text)
    return clean_text("\n".join(text_parts))


def extract_text_from_resume(file_storage) -> str:
    """
    Main entry point for extracting text from an uploaded file storage object.
    Supports PDF and DOCX.
    """
    filename = getattr(file_storage, "filename", "")
    if not is_allowed_file(filename):
        raise ValueError("Unsupported file format. Only PDF and DOCX are supported.")

    # Read data into memory
    file_bytes = file_storage.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("File exceeds maximum allowed size of 10MB.")

    ext = os.path.splitext(filename)[1].lower()
    stream = io.BytesIO(file_bytes)

    if ext == ".pdf":
        return extract_text_from_pdf(stream)
    elif ext == ".docx":
        return extract_text_from_docx(stream)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
