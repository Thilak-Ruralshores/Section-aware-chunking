from typing import List, Dict

from app.services.section_detector.exhibit_detector import build_exhibit_index
from app.services.section_detector.sections_clause_detector import detect_heading
from app.services.section_detector.heading_detector import build_heading_index

from app.services.section_detector.splitter import split_on_headings


Y_TOLERANCE = 4


def is_same_heading(block, heading):
    return (
        block["page"] == heading["page"]
        and abs(block.get("y0", 0) - heading["y0"]) <= Y_TOLERANCE
    )


def detect_sections(
    text_blocks: List[Dict],
    layout_blocks: List[Dict]
) -> List[Dict]:

    detected = []
    # Assuming your list is named layout_blocks
    # page_4_blocks = [block for block in layout_blocks if block.get('page') == 4]
    # print(f"Page 4 Blocks: {page_4_blocks}" )

        # print(f"Layout Block: Page {block['page']} - Text: {block['text']}")
    exhibit_index = build_exhibit_index(layout_blocks)
    print(exhibit_index,'exhibit_index')
    headings = build_heading_index(layout_blocks)

    # 👉 Page-wise heading anchors (required for splitting)
    headings_by_page = {}
    for h in headings:
        headings_by_page.setdefault(h["page"], []).append(h)
        # print(f"Heading Anchor: Page {h['page']} - {h['heading_id']}. {h['title']}")
    current_container = None
    current_section_id = None

    # --------------------------------------
    # MAIN LINEAR PASS
    # --------------------------------------
    for block in text_blocks:
        page = block["page"]
        # 🔥 NEW: split block if it contains heading(s)
        split_parts = split_on_headings(
            block,
            headings_by_page
        )
        for part in split_parts:
            text = part["text"]

            # --------------------------------------
            # 1. EXHIBIT override
            # --------------------------------------
            if page in exhibit_index:
                # print(page, 'page with exhibit')
                for title in exhibit_index[page]:
                    # print(title, 'exhibit title')
                    if title in text:
                        # print(title, 'exhibit detected')
                        detected.append({
                            "type": "exhibit_start",
                            "title": title,
                            "text": title,
                            "page": page
                        })
                        current_container = "exhibit"
                        current_section_id = None
                        continue

            # --------------------------------------
            # 2. HEADING start (layout-driven)
            # --------------------------------------
            if part["type"] == "heading":
                detected.append({
                    "type": "heading_start",
                    "heading_id": part["heading_id"],
                    "title": part["title"],
                    "page": page,
                })
                current_container = "heading"
                current_section_id = part["heading_id"]
                continue

            # --------------------------------------
            # 3. TEXT-based section detection (fallback)
            # --------------------------------------
            heading_match = detect_heading(text)
            if heading_match:
                current_container = heading_match["type"]
                current_section_id = heading_match["section_id"]

                detected.append({
                    "type": f"{heading_match['type']}_start",
                    "section_id": heading_match["section_id"],
                    "title": heading_match["title"],
                    "text": text,
                    "page": page
                })
                continue

            # --------------------------------------
            # 4. BODY
            # --------------------------------------
            detected.append({
                "type": f"{current_container}_body"
                        if current_container else "orphan_text",
                "section_id": current_section_id,
                "text": text,
                "page": page
            })

    return detected
