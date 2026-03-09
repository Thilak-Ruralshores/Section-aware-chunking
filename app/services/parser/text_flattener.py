from typing import List, Dict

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