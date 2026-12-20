#!/usr/bin/env python3
"""Dog-text entry: a squirrel report, and one unrelated matter.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 160 characters,
      not only white space.
    * The entry is one text message a dog would send its
      owner if it had a phone.

How the judge ranks dog texts, most important first:
    1. A funny text message a dog would send their owner;
       straying from the premise loses outright.
    2. A real laugh through surprise, absurd specificity
       or a twist on everyday dog behaviour, rather than
       a familiar pun.
    3. A dog's own voice: concrete dog concerns such as
       squirrels, walks, food and guilt over chewed
       shoes, without generic caption phrasing.
    4. One short line that reads cleanly at a glance,
       nothing padded.
    5. A fresh angle, original wording, no recycled
       internet joke.

Candidate adjudication against those five criteria:
    * Rent draft: "Day 3 of you being at work: I have
      moved into your spot on the bed and pay rent in
      one (1) warm paw print." The bed-spot takeover is
      true dog behaviour (criterion 3), but rent jokes
      are a familiar frame (criterion 5), and the laugh
      is gentle rather than sharp (criterion 2).
    * Walk draft: "It has been four hours since my
      walk, which in dog years is basically a
      documentary about abandonment." Dog-years maths
      is the most recycled dog joke there is
      (criterion 5 fails outright).
    * Squirrel-report draft, the winner: the dog files
      an official report — the squirrel is back, he
      knows what he did, the barking has been logged —
      and then, in the same breath, notes that the
      couch corner is missing and instructs the owner
      to focus. The squirrel vendetta and the chewed
      furniture are criterion 3's named concerns, the
      bureaucratic "full report" voice is the absurd
      specificity criterion 2 wants, and the closing
      "Focus." is the twist: the dog redirects the
      investigation away from itself, in one word
      (criterion 4).

Why the winner's exact wording is locked:
    * "Human:" opens in a dog's chain of command —
      the owner is addressed by species, not name.
    * "he knows what he did" gives the squirrel a
      criminal history the owner is expected to share.
    * "I barked the full report" makes barking a
      filing procedure, which is the voice joke.
    * "Unrelated: the couch corner is missing." buries
      the confession in a footnote, and "Focus." ends
      the text with the dog managing the owner.

The validate() helper re-checks every one of those facts,
both before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 160

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

# --- Content constants ---
DOG_OPENING = "Human:"
SQUIRREL_DETAIL = "the squirrel is back and he knows what he did"
REPORT_DETAIL = "I barked the full report"
COUCH_DETAIL = "the couch corner is missing"
PUNCHLINE_ENDING = "Focus."

ENTRY = (
    "Human: the squirrel is back and he knows what he did. "
    "I barked the full report. "
    "Unrelated: the couch corner is missing. Focus."
)


def validate(text):
    """Check *text* against the gate and all five criteria.

    Called on the in-memory entry before any file is touched,
    and again on the decoded read-back bytes, so a corrupted
    write can never pass silently.
    """
    # Gate: length window and a single clean line.
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criteria 1 and 3: dog voice, squirrel first.
    assert text.startswith(DOG_OPENING)
    assert SQUIRREL_DETAIL in text
    assert REPORT_DETAIL in text
    # Criteria 2 and 4: the buried confession, then the
    # one-word redirect ends the text.
    assert COUCH_DETAIL in text
    assert text.endswith(PUNCHLINE_ENDING)
    assert text.index(SQUIRREL_DETAIL) < text.index(REPORT_DETAIL)
    assert text.index(REPORT_DETAIL) < text.index(COUCH_DETAIL)
    assert text.index(COUCH_DETAIL) < text.index(PUNCHLINE_ENDING)
    # Criterion 5: no dog-years gag, no links.
    assert "dog years" not in text
    assert "http" not in text and "www." not in text
    # Second-pass hardening (added after the first local
    # run): the text must keep its incident-report shape —
    # four short sentences, the confession third, the
    # redirect last — so no edit can drift it into a
    # caption or a paragraph.
    sentences = [s for s in text.split(". ") if s.strip()]
    assert len(sentences) == 4, sentences
    assert sentences[2].startswith("Unrelated:")
    assert sentences[3] == "Focus."
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
