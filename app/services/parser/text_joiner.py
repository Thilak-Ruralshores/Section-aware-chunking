import re   
from typing import List

from app.core.patterns import (
    SECTION_PATTERN,
    CLAUSE_PATTERN,
    LETTER_PATTERN,
    ROMAN_PATTERN,
)

def join_lines(pages: List[List[str]]) -> List[List[str]]:
    """
    Join broken lines into logical paragraphs using regex anchors.
    """
    joined_pages = []

    for lines in pages:
        joined = []
        buffer = ""

        for line in lines:
            if (
                SECTION_PATTERN.match(line)
                or CLAUSE_PATTERN.match(line)
                or LETTER_PATTERN.match(line)
                or ROMAN_PATTERN.match(line)
            ):
                if buffer:
                    joined.append(buffer.strip())
                buffer = line
            else:
                buffer += " " + line

        if buffer:
            joined.append(buffer.strip())

        joined_pages.append(joined)

    return joined_pages
