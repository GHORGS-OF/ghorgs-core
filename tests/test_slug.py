"""
Tests for ghorgs_core.slug — GitHub org/user name normalization.

Empirical ground truth established 2026-03-16 via check_name_availability_bulk()
against the live GitHub GraphQL API with the 26 *-is-for orgs registered as test data.

Legend:
  EMPIRICAL   — verified against live API
  INFERRED    — follows from the documented rule, not directly tested
  UNCERTAIN   — hello--world was "taken" but collision with hello-world is possible
"""

from __future__ import annotations

import pytest

from ghorgs_core.slug import expand_pattern, github_slug, is_valid_github_name


# ---------------------------------------------------------------------------
# github_slug  — normalization
# ---------------------------------------------------------------------------

class TestGithubSlug:
    # --- case folding ---

    def test_uppercase_to_lower(self) -> None:
        # EMPIRICAL: TRAIN-OF taken, train-of taken → case-insensitive lookup
        assert github_slug("TRAIN-OF") == "train-of"

    def test_mixed_case(self) -> None:
        assert github_slug("CamelCase") == "camelcase"  # INFERRED

    def test_already_lower(self) -> None:
        assert github_slug("train-of") == "train-of"  # EMPIRICAL

    # --- emoji / non-ASCII ---

    def test_emoji_train_sandwich(self) -> None:
        # EMPIRICAL: 🚄TRAIN🚄OF🚄 → available; TRAIN-OF → taken
        # Confirms emoji is stripped and [^a-z0-9] runs → single hyphen
        assert github_slug("🚄TRAIN🚄OF🚄") == "train-of"

    def test_emoji_guitar_rock(self) -> None:
        # EMPIRICAL: 🎸rock🎸 → available; rock → taken
        assert github_slug("🎸rock🎸") == "rock"

    def test_emoji_only(self) -> None:
        # All chars map to hyphens, then stripped → empty
        assert github_slug("🚄🎸🌟") == ""

    def test_latin_extended_no_nfkd(self) -> None:
        # INFERRED: é is not in [a-z0-9] and is not decomposed
        # Result: café → caf (the é becomes a hyphen, then trailing strip)
        assert github_slug("café") == "caf"

    # --- separator handling ---

    def test_leading_dash(self) -> None:
        # EMPIRICAL: -leading → available; leading → available (not taken)
        # Slug strips leading dash
        assert github_slug("-leading") == "leading"

    def test_trailing_dash(self) -> None:
        # EMPIRICAL: trailing- → available; trailing → available (not taken)
        assert github_slug("trailing-") == "trailing"

    def test_double_dash_collapse(self) -> None:
        # UNCERTAIN: hello--world was taken (could be collision with hello-world)
        # Algorithm: consecutive non-alnum runs → single hyphen
        assert github_slug("hello--world") == "hello-world"

    def test_separator_only_collapse(self) -> None:
        # EMPIRICAL: --is-- → available; is → available (not yet taken)
        # Slug strips outer dashes, collapses inner to one
        assert github_slug("--is--") == "is"

    def test_all_dashes(self) -> None:
        assert github_slug("---") == ""

    def test_whitespace_becomes_hyphen(self) -> None:
        # INFERRED
        assert github_slug("hello world") == "hello-world"

    def test_mixed_separators(self) -> None:
        # INFERRED: space, underscore, dot all become hyphen; consecutive → one
        assert github_slug("hello_world.test foo") == "hello-world-test-foo"

    # --- alphanumeric passthrough ---

    def test_numbers_preserved(self) -> None:
        assert github_slug("abc123") == "abc123"  # INFERRED

    def test_already_clean(self) -> None:
        assert github_slug("hello-world") == "hello-world"  # INFERRED

    def test_single_letter(self) -> None:
        assert github_slug("A") == "a"  # INFERRED

    # --- A-Z pattern from live test ---

    @pytest.mark.parametrize("letter", list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    def test_az_is_for_slugs_correctly(self, letter: str) -> None:
        # EMPIRICAL: all 26 orgs were registered as lowercase slugs like a-is-for
        assert github_slug(f"{letter}-is-for") == f"{letter.lower()}-is-for"

    # --- edge cases ---

    def test_empty_string(self) -> None:
        assert github_slug("") == ""

    def test_only_digits(self) -> None:
        assert github_slug("12345") == "12345"  # INFERRED

    def test_unicode_cjk_stripped(self) -> None:
        # INFERRED: CJK characters are not [a-z0-9], become hyphens
        assert github_slug("hello世界") == "hello"

    def test_number_emoji_mix(self) -> None:
        assert github_slug("a1🔥b2") == "a1-b2"


# ---------------------------------------------------------------------------
# is_valid_github_name
# ---------------------------------------------------------------------------

class TestIsValidGithubName:
    def test_clean_slug_valid(self) -> None:
        assert is_valid_github_name("hello-world") is True

    def test_uppercase_invalid(self) -> None:
        assert is_valid_github_name("Hello") is False

    def test_leading_dash_invalid(self) -> None:
        assert is_valid_github_name("-hello") is False

    def test_trailing_dash_invalid(self) -> None:
        assert is_valid_github_name("hello-") is False

    def test_double_dash_invalid(self) -> None:
        assert is_valid_github_name("hello--world") is False

    def test_empty_invalid(self) -> None:
        assert is_valid_github_name("") is False

    def test_emoji_invalid(self) -> None:
        assert is_valid_github_name("🎸rock") is False

    def test_numbers_valid(self) -> None:
        assert is_valid_github_name("abc123") is True

    def test_single_char_valid(self) -> None:
        assert is_valid_github_name("a") is True


# ---------------------------------------------------------------------------
# expand_pattern
# ---------------------------------------------------------------------------

class TestExpandPattern:
    def test_az_suffix(self) -> None:
        result = expand_pattern("{A..Z}-is-for")
        assert len(result) == 26
        assert result[0] == "A-is-for"
        assert result[25] == "Z-is-for"

    def test_az_lower(self) -> None:
        result = expand_pattern("{a..z}")
        assert result == list("abcdefghijklmnopqrstuvwxyz")

    def test_digit_range(self) -> None:
        result = expand_pattern("prefix-{0..9}")
        assert len(result) == 10
        assert result[0] == "prefix-0"
        assert result[9] == "prefix-9"

    def test_no_range_passthrough(self) -> None:
        assert expand_pattern("hello-world") == ["hello-world"]

    def test_two_ranges_product(self) -> None:
        result = expand_pattern("{a..c}{0..2}")
        assert result == ["a0", "a1", "a2", "b0", "b1", "b2", "c0", "c1", "c2"]

    def test_range_in_middle(self) -> None:
        result = expand_pattern("x-{A..C}-y")
        assert result == ["x-A-y", "x-B-y", "x-C-y"]

    def test_single_char_range(self) -> None:
        assert expand_pattern("{Q..Q}") == ["Q"]

    def test_reversed_range_raises(self) -> None:
        with pytest.raises(ValueError):
            expand_pattern("{Z..A}")

    def test_multi_char_endpoint_raises(self) -> None:
        with pytest.raises(ValueError):
            expand_pattern("{ab..z}")
