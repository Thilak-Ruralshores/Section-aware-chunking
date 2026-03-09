import re
from collections import Counter
from typing import List, Dict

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

