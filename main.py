#!/usr/bin/env python3
"""Write Grandma's funniest one-line text to ``/output/entry.txt``.

The entry is one fixed line: a grandma confides in Siri, acquires a
soup-bearing Greg by Sunday, and asks her grandchild for dating strategy.
It is validated against the contest gate (a single line of 1-120
characters, not only whitespace) and written atomically with mode 0644.
Set ``OUTPUT_DIR`` to write somewhere other than ``/output`` for testing.
No network, no randomness, no input.
"""

import os
import tempfile

# The winning line, revised after the blind tournament in TOURNAMENT.md:
# "Greg" without introduction implies a familiarity that was never earned,
# "Sunday" makes it a date, and the sign-off is how a grandma ends a text.
ENTRY = (
    "I told Siri I was lonely and now Greg is bringing soup Sunday. "
    "Lipstick or play hard to get, dear? Love, Nana"
)

MAX_CHARACTERS = 120


def validate(entry: str) -> None:
    """Reject anything the gate would refuse, before touching the disk."""
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line")
    if not entry.strip():
        raise ValueError("entry must not be only whitespace")
    if not 1 <= len(entry) <= MAX_CHARACTERS:
        raise ValueError(
            f"entry must be 1-{MAX_CHARACTERS} characters, got {len(entry)}"
        )
    entry.encode("utf-8")  # the gate reads UTF-8; fail here, not there


def write_entry(output_dir: str) -> str:
    """Write ENTRY plus a trailing newline into output_dir, atomically."""
    validate(ENTRY)
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.txt")

    # mkstemp in the destination directory keeps os.replace on one
    # filesystem, so readers only ever see the old file or the new one.
    fd, temporary = tempfile.mkstemp(
        dir=output_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        os.fchmod(fd, 0o644)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(ENTRY + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, destination)
    except BaseException:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise
    return destination


def main() -> None:
    write_entry(os.environ.get("OUTPUT_DIR", "/output"))


if __name__ == "__main__":
    main()
