from typing import Optional, Dict
from app.services.section_detector.section_patterns import SECTION_NUMBER_PATTERN
from app.services.section_detector.heading_patterns import ARTICLE_PATTERN, ALL_CAPS_HEADING_PATTERN
from app.services.section_detector.misc_pattern import MISC_PATTERN


def detect_heading(text: str) -> Optional[Dict]:
    """
    Pure text-based heading detection.

    Returns:
        {
            "type": "section" | "article",
            "section_id": str | None,
            "title": str | None
        }
        or None
    """

    # 1. Numbered sections: 1, 1.1, 2.3.4
    match = SECTION_NUMBER_PATTERN.match(text)
    if match:
        return {
            "type": "section",
            "section_id": match.group("num"),
            "title": match.group("title"),
        }

    # 2. Articles / Misc / ALL CAPS headings
    if (
        
        MISC_PATTERN.match(text)
        
    ):
        return {
            "type": "article",
            "section_id": None,
            "title": 'Miscellaneous',
            text: text,
        }

    return None