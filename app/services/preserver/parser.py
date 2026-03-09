import fitz
from collections import Counter
from typing import List, Dict

from app.core.patterns import (
    SECTION_PATTERN,
    CLAUSE_PATTERN,
    LETTER_PATTERN,
    ROMAN_PATTERN,
)
from app.services.section_detector import detect_sections


# =========================================================
# 1. TEXT PIPELINE
# =========================================================

def extract_text_pages(pdf_path: str) -> List[str]:
    """
    Extract plain text per page.
    This is used ONLY for semantic reconstruction.
    """
    doc = fitz.open(pdf_path)
    return [page.get_text() for page in doc]


def clean_pages(pages: List[str]) -> List[List[str]]:
    """
    - Normalize line endings
    - Remove repeated headers / footers
    - Remove isolated page numbers
    """
    pages = [p.replace("\r\n", "\n").replace("\r", "\n") for p in pages]
    page_lines = [p.split("\n") for p in pages]

    line_counts = Counter(
        line.strip()
        for page in page_lines
        for line in page
        if line.strip()
    )

    cleaned_pages = []
    for page in page_lines:
        cleaned = []
        for line in page:
            stripped = line.strip()

            if not stripped:
                continue

            # page numbers
            if stripped.isdigit():
                continue

            # repeated headers / footers
            if line_counts[stripped] > len(pages) * 0.3:
                continue

            cleaned.append(stripped)

        cleaned_pages.append(cleaned)

    return cleaned_pages


def join_lines(pages: List[List[str]]) -> List[List[str]]:
    """
    Join broken lines into logical paragraphs using regex anchors.
    """
    joined_pages = []

    for lines in pages:
        joined = []
        buffer = ""

        for line in lines:
            if (
                SECTION_PATTERN.match(line)
                or CLAUSE_PATTERN.match(line)
                or LETTER_PATTERN.match(line)
                or ROMAN_PATTERN.match(line)
            ):
                if buffer:
                    joined.append(buffer.strip())
                buffer = line
            else:
                buffer += " " + line

        if buffer:
            joined.append(buffer.strip())

        joined_pages.append(joined)

    return joined_pages


def flatten_text_blocks(pages: List[List[str]]) -> List[Dict]:
    """
    Convert page-based paragraphs into linear blocks.
    """
    blocks = []

    for page_number, page in enumerate(pages, start=1):
        for para in page:
            text = para.strip()
            if not text:
                continue

            blocks.append({
                "text": text,
                "page": page_number
            })

    return blocks


# =========================================================
# 2. LAYOUT PIPELINE (ONLY FOR EXHIBITS)
# =========================================================

def extract_layout_blocks(pdf_path: str) -> List[Dict]:
    """
    Extract layout-level signals (font, bold, position).
    Used ONLY for Exhibit detection.
    """
    doc = fitz.open(pdf_path)
    blocks = []

    for page_index, page in enumerate(doc, start=1):
        page_height = page.rect.height

        page_dict = page.get_text("dict")

        for block in page_dict.get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    blocks.append({
                        "text": span["text"].strip(),
                        "page": page_index,
                        "y0": span["bbox"][1],
                        "font_size": span["size"],
                        "is_bold": "Bold" in span["font"],
                        "page_height": page_height,
                    })

    return blocks


# =========================================================
# 3. MAIN ORCHESTRATION
# =========================================================

def parse_pdf(pdf_path: str):
    """
    High-level orchestration.
    """
    # -------- TEXT PIPELINE --------
    raw_text_pages = extract_text_pages(pdf_path)
    cleaned_pages = clean_pages(raw_text_pages)
    joined_pages = join_lines(cleaned_pages)
    text_blocks = flatten_text_blocks(joined_pages)

    # -------- LAYOUT PIPELINE --------
    layout_blocks = extract_layout_blocks(pdf_path)

    # -------- MERGE --------
    sections = detect_sections(
        text_blocks=text_blocks,
        layout_blocks=layout_blocks
    )

    return sections
