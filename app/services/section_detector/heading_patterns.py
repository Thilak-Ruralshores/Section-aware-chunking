
import re


ALL_CAPS_HEADING_PATTERN = re.compile(r"^[A-Z][A-Z\s]{3,}$")
ARTICLE_PATTERN = re.compile(
    r"^ARTICLE\s+([IVXLC]+|\d+)",
    re.IGNORECASE
)

# I recognize headings like "ARTICLE I" or "ARTICLE 1" or "THIS AGREEMENT" 