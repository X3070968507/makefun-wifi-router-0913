#!/usr/bin/env python3
"""One Line: Your Wi-Fi Router Finally Confesses (make.fun entry).

The brief: ONE line, the first thing your Wi-Fi router says when it finally
confesses why it dies at the worst moment every night. Specific and absurd
beats generic; the grudge should belong to a router that survived your movie
nights, delivered deadpan. Short is strong: one sentence, read in two
seconds, no paragraph, no explanation, no list.

Gate (from the kit): /output/entry.txt must be UTF-8 text of 1 to 280
characters, not only white space. This program additionally self-checks the
stricter brief constraints (single line, single sentence, first-person
router voice, a concrete nightly-death confession, punchline at the end)
before writing anything.

Approach: a small pool of hand-written candidate confessions is scored by
transparent heuristics that mirror the judge's criteria, in the judge's
order: on-topic confession, specific/absurd grudge detail, punchline
landing at the end, surprise, and brevity. The best-scoring candidate that
passes every hard check is printed and written out. Deterministic, standard
library only, no network.
"""

from __future__ import annotations

import os
import re
import sys

MAX_CHARS = 280
MIN_CHARS = 1
# "Short is strong": aim well under the gate so the line reads in two seconds.
SOFT_MAX_CHARS = 170

# Hand-written candidate confessions. Each is the router speaking in first
# person, confessing a specific, slightly absurd grudge rather than a
# generic technical complaint.
CANDIDATES = [
    # Revision: the grudge now keeps exact accounts (214 slaps), which is
    # funnier and more router-specific than a vague complaint about abuse.
    "I die during every finale because you've slapped me 214 times for "
    "buffering, yet you still call the TV the smart one.",
    "Fine, I quit at the plot twist because for three years you have "
    "blamed me for buffering during films you were asleep for.",
    "I do not crash at 11:47 every night; I clock out, because nobody "
    "pays a router overtime to stream your ex's wedding video in 4K.",
    "Truth is, I fake my death during the finale so you will finally "
    "come and touch me; the reset button is the only affection I get.",
    "The microwave kills me at midnight and I let it, because it is "
    "the only appliance in this house that still talks to me.",
    "I die at the worst moment because the neighbour's printer has "
    "been blackmailing me with footage of me blinking at it.",
]

# Markers of a confession that is actually about dying at night.
CONFESSION_MARKERS = (
    "i die", "i quit", "i clock out", "i fake my death", "kills me",
    "i do not crash", "i crash", "i give up",
)
NIGHT_MARKERS = (
    "night", "finale", "midnight", "11:47", "plot twist", "movie",
    "film", "buffering",
)
# Concrete, absurd grudge detail: numbers, named appliances, petty motives.
SPECIFIC_MARKERS = (
    "214", "three years", "4k", "reset button", "microwave", "printer",
    "slapped", "smart one", "overtime", "blackmailing", "affection",
)
# Generic tech-support language the brief warns against.
GENERIC_PHRASES = (
    "connection", "signal", "bandwidth", "restart me", "unplug",
    "technical difficulties", "please try again", "error",
)
# A punchline should land in the final clause, not trail off.
PUNCHLINE_TAILS = (
    "smart one.", "asleep for.", "in 4k.", "affection i get.",
    "talks to me.", "blinking at it.",
)


def hard_checks(line: str) -> list[str]:
    """Return a list of brief/gate violations; empty means the line passes."""
    problems: list[str] = []
    if not (MIN_CHARS <= len(line) <= MAX_CHARS):
        problems.append(f"length {len(line)} outside {MIN_CHARS}-{MAX_CHARS}")
    if not line.strip():
        problems.append("line is only white space")
    if "\n" in line or "\r" in line:
        problems.append("line contains a newline; it must be one line")
    if line != line.strip():
        problems.append("line has leading/trailing white space")
    # One sentence: exactly one sentence-ending punctuation mark, at the end.
    enders = re.findall(r"[.!?]", line)
    if len(enders) != 1 or not line.endswith((".", "!", "?")):
        problems.append("line is not exactly one sentence")
    if "http" in line.lower() or "www." in line.lower():
        problems.append("line contains a link")
    lowered = line.lower()
    if not lowered.startswith(("i ", "fine", "truth", "the microwave")):
        problems.append("line does not open in the router's own voice")
    if not any(marker in lowered for marker in CONFESSION_MARKERS):
        problems.append("line never confesses to dying/quitting")
    if not any(marker in lowered for marker in NIGHT_MARKERS):
        problems.append("line has no nightly/movie-night anchor")
    if any(phrase in lowered for phrase in GENERIC_PHRASES):
        problems.append("line uses generic tech-support language")
    # Deadpan delivery: an exclamation mark begs for the laugh and loses it.
    if "!" in line:
        problems.append("line is not deadpan (exclamation mark)")
    # The confession needs at least one concrete, absurd detail; a bare
    # "I die because I am tired" is the generic entry the brief rejects.
    if not any(marker in lowered for marker in SPECIFIC_MARKERS):
        problems.append("line has no specific grudge detail")
    # Punchline at the end: the final clause must be short enough to land
    # as a sting rather than a trailing explanation.
    final_clause = re.split(r"[,;:]", line)[-1].strip()
    if len(final_clause.split()) > 9:
        problems.append("final clause is too long to land as a punchline")
    if not any(lowered.endswith(tail) for tail in PUNCHLINE_TAILS):
        problems.append("line does not end on a recognised punchline tail")
    try:
        line.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("line is not encodable as UTF-8")
    return problems


def score(line: str) -> float:
    """Score a candidate against the judge's criteria, most important first."""
    lowered = line.lower()
    points = 0.0
    # 1. On-topic confession of why it dies at night.
    if any(marker in lowered for marker in CONFESSION_MARKERS):
        points += 40
    if any(marker in lowered for marker in NIGHT_MARKERS):
        points += 20
    # 2. Specific and absurd grudge detail, deadpan.
    points += 6 * sum(1 for marker in SPECIFIC_MARKERS if marker in lowered)
    if re.search(r"\d", line):
        points += 5  # a precise number reads as a kept grudge
    # A counted grievance against the owner ("slapped me 214 times") is the
    # movie-night grudge the brief asks for, so it outranks a lone gag about
    # overtime or blackmail that never mentions how the owner treats it.
    if re.search(r"(slapped|kicked|restarted|blamed) me \d+ times", lowered):
        points += 12
    if "you still call" in lowered or "you call" in lowered:
        points += 6  # the insult is aimed back at the owner, deadpan
    # 3. Punchline lands at the end.
    if any(lowered.endswith(tail) for tail in PUNCHLINE_TAILS):
        points += 15
    # 4. Surprise: an unexpected motive rather than a plain complaint.
    for twist in ("blackmailing", "affection", "overtime", "smart one",
                  "asleep for", "talks to me"):
        if twist in lowered:
            points += 4
    # 5. Short is strong.
    if len(line) <= SOFT_MAX_CHARS:
        points += max(0.0, (SOFT_MAX_CHARS - len(line)) / 10.0)
    else:
        points -= (len(line) - SOFT_MAX_CHARS) / 5.0
    return points


def choose_entry() -> str:
    """Pick the highest-scoring candidate that passes every hard check."""
    eligible = [line for line in CANDIDATES if not hard_checks(line)]
    if not eligible:
        raise SystemExit("no candidate passed the brief self-checks")
    return max(eligible, key=score)


def write_entry(line: str) -> str:
    """Write to /output/entry.txt, falling back to ./entry.txt."""
    for path in ("/output/entry.txt", "./entry.txt"):
        try:
            directory = os.path.dirname(path)
            if directory:
                os.makedirs(directory, exist_ok=True)
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(line + "\n")
            return path
        except OSError:
            continue
    raise SystemExit("could not write entry.txt to /output or the cwd")


def main() -> int:
    entry = choose_entry()
    problems = hard_checks(entry)
    if problems:
        print("self-check failed: " + "; ".join(problems), file=sys.stderr)
        return 1
    print(entry)
    path = write_entry(entry)
    # Round-trip check: the file the gate reads must contain exactly the
    # checked line, so a truncated or re-encoded write can never slip out.
    with open(path, encoding="utf-8") as handle:
        written = handle.read()
    if written != entry + "\n" or hard_checks(written.strip()):
        print("written entry failed round-trip verification", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
