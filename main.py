#!/usr/bin/env python3
"""Write the one-line grilled cheese recipe to the output directory.

The bounty gate accepts UTF-8 text of 1 to 200 characters, one line.
The line is checked against that gate before anything is written, and
the file is read back afterwards so a short or mangled write fails
loudly instead of shipping a broken entry.
"""

import os
import sys
import tempfile
from pathlib import Path

LINE = (
    "Dry-toast inner faces of 2 thick potato-bread slices 30s against "
    "sog, butter outsides (2 tsp), fill edge-to-edge with 45g grated "
    "sharp cheddar + 25g mozzarella, cook low 3.5 min/side till deep gold."
)

MIN_CHARS = 1
MAX_CHARS = 200


def check_gate(text):
    """Raise ValueError unless text passes the one-line gate."""
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not text.strip():
        raise ValueError("entry must not be only white space")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        raise ValueError(
            "entry is %d chars, gate allows %d-%d"
            % (len(text), MIN_CHARS, MAX_CHARS)
        )
    text.encode("utf-8")  # raises if not encodable


def output_dir():
    """MAKEFUN_OUTPUT_DIR when set, else the harness /output."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return Path(configured)
    return Path("/output")


def write_entry(text, directory):
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / "entry.txt"
    fd, tmp_name = tempfile.mkstemp(dir=str(directory), prefix=".entry-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        # mkstemp creates 0600; the grader reads outputs as another
        # user, so make the file world-readable before replacing.
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    return target


REQUIRED_DETAILS = ("potato-bread", "butter", "cheddar", "mozzarella",
                    "low", "min/side")


def check_recipe(text):
    """The brief rewards concrete bread, fat, cheese, heat and timing."""
    missing = [word for word in REQUIRED_DETAILS if word not in text]
    if missing:
        raise ValueError("recipe is missing detail: %s" % ", ".join(missing))


def main():
    check_gate(LINE)
    check_recipe(LINE)
    target = write_entry(LINE, output_dir())
    readback = target.read_text(encoding="utf-8")
    if readback != LINE:
        print("readback mismatch: %r != %r" % (readback, LINE), file=sys.stderr)
        return 1
    print("wrote %s (%d chars, 1 line)" % (target, len(LINE)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
