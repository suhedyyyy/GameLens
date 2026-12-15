"""Keep terminal output readable on streams with restricted encodings."""

import sys
from typing import TextIO


def encodable_text(text: str, stream: TextIO) -> str:
    """Preserve supported characters and escape only unrepresentable ones."""
    encoding = getattr(stream, "encoding", None)
    if encoding:
        try:
            text.encode(encoding)
        except UnicodeEncodeError:
            return text.encode(encoding, errors="backslashreplace").decode(encoding)
    return text


def print_text(text: str) -> None:
    print(encodable_text(text, sys.stdout))
