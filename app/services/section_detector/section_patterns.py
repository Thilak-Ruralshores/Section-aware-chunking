
import re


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

# I recognize section numbers like: