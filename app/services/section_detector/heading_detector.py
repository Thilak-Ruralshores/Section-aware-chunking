import re
from typing import List, Dict

NUMBER_ONLY_PATTERN = re.compile(r"^(?P<num>\d{1,2})\.?$")
DECIMAL_SECTION_PATTERN = re.compile(r"^\d+\.\d+")
Y_TOLERANCE = 3


def build_heading_index(blocks: List[Dict]) -> List[Dict]:
    """
    Detect clause-level headings using:
    - NON-decimal heading numbers (1, 2, 10)
    - ONLY bold text as heading title
    - Title may span multiple lines
    - Title STOPS when bold stops (even mid-line)
    """

    headings: List[Dict] = []
    total_blocks = len(blocks)
    idx = 0

    while idx < total_blocks:
        block = blocks[idx]
        text = block["text"].strip()

        # Skip decimal sections like 2.1
        if DECIMAL_SECTION_PATTERN.match(text):
            idx += 1
            continue

        # Match heading number only
        m = NUMBER_ONLY_PATTERN.match(text)
        if not m:
            idx += 1
            continue

        heading_id = m.group("num")
        page = block["page"]
        y0 = block["y0"]

        title_parts = []
        j = idx + 1

        # ------------------------------
        # Collect ONLY bold title spans
        # ------------------------------
        while j < total_blocks:
            candidate = blocks[j]

            if candidate["page"] != page:
                break

            bold = (candidate.get("bold_text") or "").strip()
            full = candidate["text"].strip()

            if not bold:
                break

            title_parts.append(bold)

            # 🚨 Stop immediately if bold != full line
            # Means bold ended mid-line
            if bold != full:
                break

            j += 1

        if title_parts:
            headings.append({
                "heading_id": heading_id,
                "title": " ".join(title_parts).rstrip("."),
                "page": page,
                "y0": y0,
            })

            idx = j
        else:
            idx += 1

    return headings
