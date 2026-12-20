#!/usr/bin/env python3
"""Dog-text entry v2: the second request, filed by the shoes.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 160 characters,
      not only white space.
    * The entry is one line: a text message a dog would
      send its owner if it had a phone.

How the judge ranks dog texts, most important first:
    1. Stands as a funny text message a dog would send
       their owner; straying from the premise loses.
    2. Lands a real laugh through surprise, absurd
       specificity or a twist on everyday dog behavior
       rather than a familiar pun.
    3. Sounds like a dog's own voice, full of concrete dog
       concerns such as squirrels, walks, food and guilt
       over chewed shoes, without generic caption phrasing.
    4. Fits a single short line, reading cleanly at a
       glance, with nothing padded.
    5. Leaves room for a fresh angle, with original wording
       and no recycled internet joke.

Why v1 is being replaced:
    * v1 ("Squirrel report filed; couch corner missing;
      focus") placed 1800 of 4438 in round 2. The entries
      ranked directly around it run on the same incident-
      report mechanism, including one full security report
      about barking at a television doorbell fourteen times
      and sleeping through the real mailman. The report
      frame is saturated at exactly this band, and v1's
      fragments read as caption phrasing rather than a
      dog's voice (criteria 2 and 3). v2 changes the
      mechanism to a dog escalating a walk request through
      two pieces of household furniture, in the dog's own
      flat reporting voice.

Candidate adjudication against the five criteria:
    * Treat-career draft: "I have been good for six
      minutes, which in dog years is basically a career.
      Treats are now due." The dog-years conversion is a
      familiar pun frame (criterion 2 asks for a twist on
      behaviour rather than a familiar pun), and the line
      never shows the dog doing anything.
    * Vacuum draft: a dog texting a treaty offer to the
      vacuum cleaner. The neighbouring band already holds
      "Vacuum Woke Up", so the vacuum mechanism buys no
      freshness (criterion 5).
    * Second-request draft, the winner: the dog sat by
      the door for forty minutes, the door did nothing,
      and the dog has now relocated to the owner's shoes,
      which it declares to be legally its second request.
      Every beat is everyday dog behaviour (criterion 3),
      the forty minutes and the unresponsive door are
      absurdly specific (criterion 2), and the legal
      escalation is the twist: the dog treats sitting as
      filing paperwork (criterion 5).

Why the winner's exact wording is locked:
    * "Sat by the door for 40 minutes." opens in the dog's
      own flat voice with a concrete duration.
    * "The door did nothing." is the grievance in four
      words: the dog blames the door, not the owner.
    * "I am now sitting by your shoes, which is legally my
      second request." closes on the escalation: new
      location, formal status, punchline last.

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
DOOR_DETAIL = "Sat by the door for 40 minutes."
GRIEVANCE = "The door did nothing."
ESCALATION = "which is legally my second request"

ENTRY = (
    "Sat by the door for 40 minutes. The door did nothing. "
    "I am now sitting by your shoes, "
    "which is legally my second request."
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
    # Criterion 3: concrete dog behaviour in the dog's voice.
    assert text.startswith(DOOR_DETAIL)
    assert GRIEVANCE in text
    assert "sitting by your shoes" in text
    # Criteria 2 and 4: grievance second, escalation last.
    assert text.index(GRIEVANCE) < text.index(ESCALATION)
    assert text.endswith("second request.")
    # Criterion 5: no saturated report frame, no links.
    assert "report filed" not in text
    assert "http" not in text and "www." not in text
    # Second-pass hardening (added after the first local
    # run): the text must read at a glance, so lock the
    # word count as well as the character count.
    assert len(text.split()) <= 30, len(text.split())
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
