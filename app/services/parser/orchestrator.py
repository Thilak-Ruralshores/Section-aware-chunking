from app.services.parser.text_extractor import extract_text_pages
from app.services.parser.text_cleaner import clean_pages
from app.services.parser.text_joiner import join_lines
from app.services.parser.text_flattener import flatten_text_blocks
from app.services.parser.layout_extractor import extract_layout_blocks
from app.services.section_detector.orchestrator import detect_sections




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
