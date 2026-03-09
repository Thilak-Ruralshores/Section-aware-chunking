import fitz  # PyMuPDF
from typing import List, Dict

def extract_text_pages(pdf_path: str) -> List[str]:
    """
    Extract plain text per page.
    This is used ONLY for semantic reconstruction.
    """
    doc = fitz.open(pdf_path)
    return [page.get_text() for page in doc]