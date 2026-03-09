import re
from statistics import median
from typing import List, Dict
from app.services.section_detector.exhibit_pattern import EXHIBIT_TEXT_PATTERN
# from collections import defaultdict
from app.services.section_detector.concatenate_pages import build_page_text
def exhibit_position_ok(
    exhibit_text: str,
    page_text: str,
    max_chars_before: int = 20
) -> bool:
    """
    Returns True if Exhibit appears early in page text.
    """
    idx = page_text.upper().find(exhibit_text.upper())
    if idx == -1:
        return False
    return idx <= max_chars_before


def build_exhibit_index(layout_blocks: List[Dict]) -> Dict[int, List[str]]:
    """
    Detect TRUE Exhibit headings using layout + page-text semantics.
    """

    index: Dict[int, List[str]] = {}

    if not layout_blocks:
        return index

    font_sizes = [b["font_size"] for b in layout_blocks]
    median_font = median(font_sizes)

    # 🔑 Build page-level text once
    page_text_map = build_page_text(layout_blocks)

    for block in layout_blocks:
        text = block["text"].strip()

        # 1️⃣ Regex gate
        if not EXHIBIT_TEXT_PATTERN.match(text):
            continue

        # 2️⃣ Length gate
        if len(text) > 50:
            continue

        # 3️⃣ Visual emphasis
        bold_ratio = len(block.get("bold_text") or "") / max(len(text), 1)

        emphasized = (
            bold_ratio >= 0.6 or
            block["font_size"] >= 1.25 * median_font
        )

        # 4️⃣ Isolation
        narrow_line = block["line_width"] <= block["page_width"] * 0.45
        centered = block["center_offset"] <= block["page_width"] * 0.06

        # 5️⃣ Position in page text (🚨 NEW)
        page_text = page_text_map.get(block["page"], "")
        early_in_page = exhibit_position_ok(text, page_text, max_chars_before=20)

        # ✅ FINAL DECISION
        if emphasized and narrow_line and early_in_page:
            index.setdefault(block["page"], []).append(text)

    return index
