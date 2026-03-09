import re

SECTION_PATTERN = re.compile(
    r"^(ARTICLE\s+\d+|\d+\.\s+[A-Z][A-Za-z\s]+)$"
)

CLAUSE_PATTERN = re.compile(
    r"^\d+(\.\d+)+"
)

ATOMIC_PATTERN = re.compile(
    r"^\d+(\.\d+){3,}"
)

LETTER_PATTERN = re.compile(
    r"^\([a-z]\)"
)

ROMAN_PATTERN = re.compile(
    r"^\([ivxlcdm]+\)"
)
