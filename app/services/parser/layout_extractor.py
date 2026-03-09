import fitz  # PyMuPDF
from typing import List, Dict

def extract_layout_blocks(pdf_path: str) -> List[Dict]:
    """
    Extract LINE-level layout signals for heading detection.
    """
    doc = fitz.open(pdf_path)
    layout_blocks = []

    for page_number, page in enumerate(doc, start=1):
        page_height = page.rect.height
        page_width = page.rect.width
        page_mid_x = page_width / 2

        page_dict = page.get_text("dict")

        for block in page_dict.get("blocks", []):
            if "lines" not in block:
                continue

            for line in block["lines"]:
                spans = line["spans"]
                if not spans:
                    continue

                # Merge span text into full line
                full_text = "".join(span["text"] for span in spans).strip()
                bold_text = "".join(span["text"] for span in spans if "Bold" in span["font"]).strip()
                if not full_text:
                    continue

                # Line bounding box
                x0, y0, x1, y1 = line["bbox"]

                layout_blocks.append({
                    "text": full_text,
                    "bold_text": bold_text or None,
                    "page": page_number,
                    "y0": y0,
                    "x0": x0,
                    "x1": x1,
                    "line_width": x1 - x0,
                    "left_margin": x0,
                    "right_margin": page_width - x1,
                    "center_offset": abs((x0 + x1) / 2 - page_mid_x),
                    "font_size": max(span["size"] for span in spans),
                    "is_bold": any("Bold" in span["font"] for span in spans),
                    "page_height": page_height,
                    "page_width": page_width,
                })

    return layout_blocks