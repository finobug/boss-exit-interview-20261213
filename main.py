#!/usr/bin/env python3
"""Boss Exit Interview entry.

Writes one unsendable line for the boss to the destination path given as the
first command-line argument, or to ``/output/entry.txt`` by default. The
output is written atomically as UTF-8 with a single trailing newline so a
grader never observes a partially written file.
"""

import os
import sys
import tempfile
from pathlib import Path

TEXT = "Thanks for moving my 1:1 to 6 p.m. Friday again — I've started calling it my exit interview, just with worse catering."
LIMIT = 200
DEFAULT_DESTINATION = Path("/output/entry.txt")


def validate_text(text: str, limit: int = LIMIT) -> None:
    """Raise ``ValueError`` unless *text* is a single line within *limit*.

    Checks run cheapest-first: type and emptiness, then length, then
    line breaks and surrounding whitespace. The entry text itself is
    never modified here; validation only accepts or rejects it.
    """
    if not isinstance(text, str):
        raise ValueError(f"entry text must be str, got {type(text).__name__}")
    if not text:
        raise ValueError("entry text must not be empty")
    if len(text) > limit:
        raise ValueError(
            f"entry text is {len(text)} characters, over the {limit}-character limit"
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry text must be a single line without line breaks")
    if text != text.strip():
        raise ValueError("entry text must not have leading or trailing whitespace")


def resolve_destination(argv: list[str]) -> Path:
    """Return the output path from *argv*, or the default destination."""
    if len(argv) > 2:
        raise ValueError(f"expected at most one argument, got {len(argv) - 1}")
    if len(argv) == 2:
        if not argv[1]:
            raise ValueError("destination path must not be empty")
        return Path(argv[1])
    return DEFAULT_DESTINATION


def write_atomically(destination: Path, text: str) -> None:
    """Write *text* plus a trailing newline to *destination* atomically.

    The content is first written to a temporary file in the destination
    directory, flushed to disk, and then renamed over the destination with
    ``os.replace`` so readers only ever see the old file or the complete
    new one. Encoding is explicitly UTF-8 with ``\\n`` line endings.
    """
    parent = destination.parent if str(destination.parent) else Path(".")
    parent.mkdir(parents=True, exist_ok=True)

    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temp_path = Path(handle.name)
            handle.write(text + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_path, destination)
        os.chmod(destination, 0o644)  # grader reads output as another user
        temp_path = None
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    """Validate the entry text and write it to the destination."""
    args = sys.argv if argv is None else argv
    validate_text(TEXT)
    destination = resolve_destination(args)
    write_atomically(destination, TEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
