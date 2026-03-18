"""
GitHub org/user name slug normalization.

GitHub's public rule (from docs): org/user names may only contain alphanumeric
characters or single hyphens, and cannot begin or end with a hyphen.

Empirically verified behaviour (GHORGS AWG26, 2026-03-16):
  - The GraphQL API does NOT normalize inputs — it queries the literal string.
    So querying 🚄TRAIN🚄OF🚄 always returns "available" even if TRAIN-OF is taken.
  - Normalization must happen client-side before the API call.

Algorithm (inferred from docs + empirical test results):
  1. Lowercase.
  2. Replace any run of characters outside [a-z0-9] with a single hyphen.
     This covers emoji, unicode, whitespace, punctuation, consecutive dashes.
  3. Strip leading and trailing hyphens.

Note on NFKD: we do NOT apply Unicode NFKD decomposition before stripping.
GitHub's web UI does not appear to map ñ → n.  If this changes, add a
unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode() step
before the regex substitution.

Note on double-dashes: The empirical result for hello--world showed "taken",
which is ambiguous (someone may have the org hello-world whose slug collides).
Our algorithm collapses consecutive non-alnum runs to one hyphen, meaning
hello--world → hello-world.  This is the correct interpretation given the docs.
"""

from __future__ import annotations

import re
import string

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def github_slug(name: str) -> str:
    """
    Normalise *name* to the GitHub org/user slug that would actually be stored.

    Returns an empty string if the input contains no alphanumeric ASCII
    characters (i.e. the slug would be rejected by GitHub).

    Examples
    --------
    >>> github_slug("TRAIN-OF")
    'train-of'
    >>> github_slug("🚄TRAIN🚄OF🚄")
    'train-of'
    >>> github_slug("  hello  world  ")
    'hello-world'
    >>> github_slug("-leading")
    'leading'
    >>> github_slug("trailing-")
    'trailing'
    >>> github_slug("--is--")
    'is'
    >>> github_slug("hello--world")
    'hello-world'
    >>> github_slug("🎸rock🎸")
    'rock'
    >>> github_slug("---")
    ''
    >>> github_slug("café")
    'caf'
    >>> github_slug("A-is-for")
    'a-is-for'
    """
    s = name.lower()
    s = _SLUG_RE.sub("-", s)
    s = s.strip("-")
    return s


def is_valid_github_name(name: str) -> bool:
    """
    Return True if *name* is already a valid GitHub org/user slug.

    A valid slug is non-empty, contains only [a-z0-9-], does not start or end
    with a hyphen, and contains no consecutive hyphens.
    """
    if not name:
        return False
    if name != github_slug(name):
        return False
    if "--" in name:
        return False
    return True


def expand_pattern(pattern: str) -> list[str]:
    """
    Expand a brace-range pattern into a list of name candidates.

    Supported syntax: ``{A..Z}``, ``{a..z}``, ``{0..9}`` anywhere in the string.
    Multiple ranges are expanded as a product.

    Examples
    --------
    >>> expand_pattern("{A..Z}-is-for")
    ['A-is-for', 'B-is-for', ..., 'Z-is-for']
    >>> expand_pattern("prefix-{0..9}")
    ['prefix-0', 'prefix-1', ..., 'prefix-9']
    >>> expand_pattern("{a..c}{0..2}")
    ['a0', 'a1', 'a2', 'b0', 'b1', 'b2', 'c0', 'c1', 'c2']
    >>> expand_pattern("no-range")
    ['no-range']
    """
    _BRACE_RE = re.compile(r"\{([^{}]+?)\.\.([^{}]+?)\}")

    # Find all ranges
    ranges: list[tuple[str, str, str]] = []  # (full_match, start, end)
    for m in _BRACE_RE.finditer(pattern):
        ranges.append((m.group(0), m.group(1), m.group(2)))

    if not ranges:
        return [pattern]

    # Build list of (placeholder, options) pairs
    segments: list[list[str]] = []
    remainder = pattern
    _split_re = _BRACE_RE

    # Split the pattern into literal parts and range parts, in order
    parts: list[str | list[str]] = []
    last = 0
    for m in _BRACE_RE.finditer(pattern):
        if m.start() > last:
            parts.append(pattern[last : m.start()])
        start_char, end_char = m.group(1), m.group(2)
        parts.append(_char_range(start_char, end_char))
        last = m.end()
    if last < len(pattern):
        parts.append(pattern[last:])

    # Cartesian product of all list parts
    results = [""]
    for part in parts:
        if isinstance(part, str):
            results = [r + part for r in results]
        else:
            results = [r + c for r in results for c in part]

    return results


def _char_range(start: str, end: str) -> list[str]:
    """
    Return characters/digits from *start* to *end* inclusive.

    Works for single ASCII letters (A..Z, a..z) and digits (0..9).
    Raises ValueError for unsupported ranges.
    """
    if len(start) != 1 or len(end) != 1:
        raise ValueError(f"Range endpoints must be single characters: {start!r}..{end!r}")
    s, e = ord(start), ord(end)
    if s > e:
        raise ValueError(f"Range start {start!r} is after end {end!r}")
    return [chr(c) for c in range(s, e + 1)]
