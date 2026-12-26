"""Two Drops Left: The Passive-Aggressive Coffee Machine Note.

A make.fun entry: one hilariously polite passive-aggressive line to tape
to the shared coffee machine after someone left two drops in the pot.
"""

import os
import tempfile
from pathlib import Path

LINE = (
    "Thank you to whoever generously left two drops: just enough to "
    "moisturize an empty mug, not coffee \u2014 next time, refill the "
    "shared pot or heroically finish it. We believe in you."
)


def validate(line: str) -> str:
    """Return the line if it satisfies the 1-180 character gate."""
    if not isinstance(line, str):
        raise TypeError("LINE must be a string")
    if line != line.strip() or "\n" in line or "\r" in line:
        raise ValueError("LINE must be a single line with no outer whitespace")
    if not 1 <= len(line) <= 180:
        raise ValueError(f"LINE must be 1-180 characters, got {len(line)}")
    return line


def _output_path() -> Path:
    """Prefer /output/entry.txt when available, else ./output/entry.txt."""
    root_output = Path("/output")
    if root_output.is_dir() and os.access(root_output, os.W_OK):
        return root_output / "entry.txt"
    return Path(__file__).resolve().parent / "output" / "entry.txt"


def main() -> None:
    line = validate(LINE)
    destination = _output_path()
    destination.parent.mkdir(parents=True, exist_ok=True)

    # Atomic write: complete a temp file in the same directory, then rename.
    fd, temp_name = tempfile.mkstemp(
        dir=destination.parent, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(temp_name, 0o644)  # mkstemp is 0600; grader reads as another user
        os.replace(temp_name, destination)
    except BaseException:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise

    print(line)
    print(f"Character count: {len(line)}")


if __name__ == "__main__":
    main()
