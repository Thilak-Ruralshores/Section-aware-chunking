from collections import defaultdict
from typing import Dict, List
def build_page_text(layout_blocks: List[Dict]) -> Dict[int, str]:
    """
    Concatenate text per page in visual reading order.
    """
    pages = defaultdict(list)

    for b in layout_blocks:
        pages[b["page"]].append(b)

    page_text = {}

    for page, blocks in pages.items():
        blocks_sorted = sorted(blocks, key=lambda x: (x["y0"], x["x0"]))
        full_text = " ".join(b["text"] for b in blocks_sorted)
        page_text[page] = full_text

    return page_text