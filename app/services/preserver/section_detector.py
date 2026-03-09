import re
from typing import List, Dict
from statistics import median


# =========================================================
# REGEX PATTERNS (TEXT PIPELINE)
# =========================================================

SECTION_NUMBER_PATTERN = re.compile(
    r"""
    ^
    (?P<num>\d+(?:\.\d+)*)
    \s*
    (?:[:.\)]\s*)?
    (?P<title>[A-Z][^\n]{0,100})?
    """,
    re.VERBOSE
)

ALL_CAPS_HEADING_PATTERN = re.compile(r"^[A-Z][A-Z\s]{3,}$")

ARTICLE_PATTERN = re.compile(
    r"^ARTICLE\s+([IVXLC]+|\d+)",
    re.IGNORECASE
)

EXHIBIT_TEXT_PATTERN = re.compile(
    r"^(EXHIBIT|SCHEDULE|ADDENDUM)\s+[A-Z0-9IVXLC]+",
    re.IGNORECASE
)

MISC_PATTERN = re.compile(
    r"^(MISCELLANEOUS|GENERAL PROVISIONS)$",
    re.IGNORECASE
)


# =========================================================
# LAYOUT EXHIBIT DETECTOR
# =========================================================

def build_exhibit_index(layout_blocks: List[Dict]) -> Dict[int, List[str]]:
    """
    Identify Exhibit headings using layout signals.
    Returns: { page_number: [exhibit_titles] }
    """
    index = {}

    font_sizes = [b["font_size"] for b in layout_blocks]
    median_font = median(font_sizes) if font_sizes else 10

    for block in layout_blocks:
        text = block["text"]

        if not EXHIBIT_TEXT_PATTERN.match(text):
            continue

        top_of_page = block["y0"] < block["page_height"] * 0.2
        emphasis = block["is_bold"] or block["font_size"] >= 1.2 * median_font
        short = len(text) < 80

        if top_of_page and emphasis and short:
            index.setdefault(block["page"], []).append(text)

    return index


# =========================================================
# SECTION DETECTION (MERGED LOGIC)
# =========================================================

def detect_sections(
    text_blocks: List[Dict],
    layout_blocks: List[Dict]
) -> List[Dict]:

    detected = []

    exhibit_index = build_exhibit_index(layout_blocks)

    current_container = None
    current_section_id = None

    for block in text_blocks:
        text = block["text"]
        page = block["page"]

        # --------------------------------------------------
        # 1. EXHIBIT OVERRIDE (layout wins)
        # --------------------------------------------------
        if page in exhibit_index:
            for title in exhibit_index[page]:
                if title in text:
                    current_container = "exhibit"
                    current_section_id = None

                    detected.append({
                        "type": "exhibit_start",
                        "title": title,
                        "text": title,
                        "page": page
                    })
                    break

        # --------------------------------------------------
        # 2. TEXT-BASED DETECTION
        # --------------------------------------------------
        section_match = SECTION_NUMBER_PATTERN.match(text)
        article_match = ARTICLE_PATTERN.match(text)
        caps_match = ALL_CAPS_HEADING_PATTERN.match(text)
        misc_match = MISC_PATTERN.match(text)

        if section_match:
            current_container = "clause"
            current_section_id = section_match.group("num")

            detected.append({
                "type": "section_start",
                "section_id": current_section_id,
                "title": section_match.group("title"),
                "text": text,
                "page": page
            })

        elif misc_match or article_match or caps_match:
            current_container = "article"
            current_section_id = None

            detected.append({
                "type": "article_start",
                "title": text,
                "text": text,
                "page": page
            })

        else:
            detected.append({
                "type": f"{current_container}_body" if current_container else "orphan_text",
                "section_id": current_section_id,
                "text": text,
                "page": page
            })

    return detected




# Mock orchestrator section-detector:
# from typing import List, Dict

# from app.services.section_detector.exhibit_detector import build_exhibit_index
# from app.services.section_detector.sections_clause_detector import detect_heading
# from app.services.section_detector.heading_detector import (
#     build_heading_index,
#     extract_heading_intro_text
# )


# def detect_sections(
#     text_blocks: List[Dict],
#     layout_blocks: List[Dict]
# ) -> List[Dict]:

#     detected: List[Dict] = []

#     # --------------------------------------
#     # 1. Layout-driven indexes
#     # --------------------------------------
#     exhibit_index = build_exhibit_index(layout_blocks)
#     headings = build_heading_index(layout_blocks)

#     # Build lookup for fast access
#     heading_by_page = {}
#     for h in headings:
#         heading_by_page.setdefault(h["page"], []).append(h)

#     # --------------------------------------
#     # Runtime state
#     # --------------------------------------
#     current_container = None
#     current_section_id = None
#     consumed_heading_ids = set()

#     # --------------------------------------
#     # 2. MAIN LINEAR PASS (CLEANED TEXT)
#     # --------------------------------------
#     for block in text_blocks:
#         text = block["text"]
#         page = block["page"]

#         # --------------------------------------
#         # EXHIBIT override
#         # --------------------------------------
#         if page in exhibit_index:
#             for title in exhibit_index[page]:
#                 if title in text:
#                     detected.append({
#                         "type": "exhibit_start",
#                         "title": title,
#                         "text": title,
#                         "page": page
#                     })
#                     current_container = "exhibit"
#                     current_section_id = None
#                     break

#         # --------------------------------------
#         # HEADING detection (layout-triggered)
#         # --------------------------------------
#         for heading in heading_by_page.get(page, []):
#             if heading["heading_id"] in consumed_heading_ids:
#                 continue

#             # Match by TITLE presence, not y0
#             if heading["title"] in text:
#                 consumed_heading_ids.add(heading["heading_id"])

#                 detected.append({
#                     "type": "heading_start",
#                     "heading_id": heading["heading_id"],
#                     "title": heading["title"],
#                     "page": page
#                 })

#                 # 🔥 IMMEDIATE intro extraction
#                 intro_text = extract_heading_intro_text(
#     layout_blocks,
#     heading
# )


#                 if intro_text:
#                     detected.append({
#                         "type": "heading_intro",
#                         "heading_id": heading["heading_id"],
#                         "text": intro_text,
#                         "page": page
#                     })

#                 current_container = "heading"
#                 current_section_id = heading["heading_id"]
#                 break

#         # --------------------------------------
#         # TEXT-based fallback heading detection
#         # --------------------------------------
#         heading_match = detect_heading(text)
#         if heading_match:
#             current_container = heading_match["type"]
#             current_section_id = heading_match["section_id"]

#             detected.append({
#                 "type": f"{heading_match['type']}_start",
#                 "section_id": heading_match["section_id"],
#                 "title": heading_match["title"],
#                 "text": text,
#                 "page": page
#             })
#             continue

#         # --------------------------------------
#         # BODY
#         # --------------------------------------
#         detected.append({
#             "type": f"{current_container}_body" if current_container else "orphan_text",
#             "section_id": current_section_id,
#             "text": text,
#             "page": page
#         })

#     return detected
