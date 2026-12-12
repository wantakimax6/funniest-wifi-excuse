"""The Funniest One-Line Excuse Your Wi-Fi Gave for Dropping.

Writes the router's excuse as a single line of at most 200 characters to
``entry.txt`` in the output directory. The directory comes from the
``MAKEFUN_OUTPUT_DIR`` environment variable when set and defaults to
``/output``, as the bounty rules require. Nothing is written into the
repository, so the program also works when the repo is mounted read-only
and when it is launched from any working directory.
"""

from __future__ import annotations

import os
from pathlib import Path

# The joke is built from one concrete router detail most entries skip:
# the WPS pairing button. A toddler presses it, the router pairs with the
# neighbour's television almost instantly, and the dropped connection
# becomes the router avoiding an awkward confession about its new family.
EXCUSE = (
    "Sorry — your toddler pressed my WPS button, I paired with the "
    "neighbour's TV in eight seconds, and dropping you was easier than "
    "explaining my second family."
)

MAX_CHARACTERS = 200


def validate_excuse(text: str) -> str:
    """Return ``text`` if it satisfies the gate, otherwise raise.

    The sealed gate wants UTF-8 text of 1 to 200 characters that is not
    only white space. This entry promises more than the gate: exactly one
    spoken line, in the router's own voice, with the WPS detail that the
    joke depends on. Checking those promises here means a careless edit
    fails loudly instead of silently shipping an invalid or off-brief line.
    """
    if not isinstance(text, str):
        raise TypeError("excuse must be a string")
    if not text or not text.strip():
        raise ValueError("excuse must not be empty or whitespace-only")
    if text != text.strip():
        raise ValueError("excuse must not have leading or trailing space")
    if not 1 <= len(text) <= MAX_CHARACTERS:
        raise ValueError(
            f"excuse is {len(text)} characters, outside the "
            f"1-{MAX_CHARACTERS} character range"
        )
    if any(ch in text for ch in ("\n", "\r", "\t", "\v", "\f", "\0")):
        raise ValueError("excuse must be one line without control characters")
    if "  " in text:
        raise ValueError("excuse must not contain double spaces")
    if any(ch != " " and ch.isspace() for ch in text):
        raise ValueError("excuse must use plain spaces only")
    # The line must survive a strict UTF-8 round trip byte for byte; the
    # em dash is intentional and must not degrade into a replacement glyph.
    if text.encode("utf-8", errors="strict").decode("utf-8", errors="strict") != text:
        raise ValueError("excuse is not clean UTF-8 text")
    if "\ufffd" in text:
        raise ValueError("excuse must not contain replacement characters")
    # Router's own voice: first person, owning the drop rather than
    # reporting on some other network from the outside.
    lowered = text.lower()
    for required in ("sorry", "my wps button", "i paired", "dropping you"):
        if required not in lowered:
            raise ValueError(f"excuse is missing its router detail: {required!r}")
    if "http://" in lowered or "https://" in lowered or "www." in lowered:
        raise ValueError("excuse must not contain a link")
    if not text.endswith("."):
        raise ValueError("excuse should land as one finished spoken line")
    # One spoken sentence, not a paragraph in disguise: the only full stop
    # is the closing one, and the word count stays in the range a person
    # would actually say out loud before the connection comes back.
    if text.count(".") != 1:
        raise ValueError("excuse must be exactly one sentence")
    if ".." in text or "!!" in text or "??" in text:
        raise ValueError("excuse must not use doubled punctuation")
    words = text.split(" ")
    if not 10 <= len(words) <= 40:
        raise ValueError(
            f"excuse is {len(words)} words, outside the 10-40 spoken-line range"
        )
    # A standalone em dash is a spoken pause, not a word; any other token
    # made only of sentence punctuation would be a stray mark, not speech.
    if any(word != "—" and not word.strip(".,;:!?\"'()") for word in words):
        raise ValueError("excuse must not contain punctuation-only words")
    return text


def output_path() -> Path:
    """Resolve where ``entry.txt`` goes, independent of the working dir."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    directory = Path(configured) if configured else Path("/output")
    return directory / "entry.txt"


def main() -> None:
    excuse = validate_excuse(EXCUSE)
    destination = output_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    # No trailing newline: the file holds exactly the one reviewed line.
    destination.write_text(excuse, encoding="utf-8")
    # The grader reads the file as another user, so pin a world-readable
    # mode instead of inheriting whatever umask the sandbox happens to set.
    os.chmod(destination, 0o644)
    written = destination.read_bytes()
    if written != excuse.encode("utf-8"):
        raise OSError("written entry does not match the validated excuse")
    if b"\n" in written or b"\r" in written:
        raise OSError("written entry must contain exactly one line")


if __name__ == "__main__":
    main()
