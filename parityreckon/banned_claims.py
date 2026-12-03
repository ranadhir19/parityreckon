"""Pre-registered banned-claims list (probe design, 2026-12-03).

parityreckon measures token counts and prices. It renders no judgement
about how well any model answers in any language, and its reports must
never drift into such claims. The report renderer scans its own output
against this list and refuses to emit a report that contains any of
these phrases (case-insensitive substring match).

This module is the one place the phrases are written down; the scan in
report.py applies to generated reports, and the self-tests apply it to
the README and docs as well.
"""

BANNED_CLAIMS = (
    "answer quality",
    "quality of answers",
    "response quality",
    "better answer",
    "worse answer",
    "better responses",
    "worse responses",
    "more accurate",
    "less accurate",
    "higher quality",
    "lower quality",
    "quality parity",
    "understands better",
    "understands worse",
    "task performance",
    "downstream performance",
    "reasoning quality",
    "translation quality",
    "smarter",
)


def find_banned(text):
    """Return the banned phrases present in text (case-insensitive)."""
    low = text.lower()
    return [p for p in BANNED_CLAIMS if p in low]
