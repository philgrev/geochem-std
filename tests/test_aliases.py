"""Tests for header alias resolution."""

from __future__ import annotations

from geochem_std.aliases import resolve_aliases


def test_resolves_common_aliases():
    cols = ["BHID", "Sample No", "From_m", "To_m", "Au_ppm"]
    result = resolve_aliases(cols)

    assert result.matches["HOLE_ID"].raw == "BHID"
    assert result.matches["SAMPLE_ID"].raw == "Sample No"
    assert result.matches["FROM_DEPTH"].raw == "From_m"
    assert result.matches["TO_DEPTH"].raw == "To_m"
    assert result.matches["HOLE_ID"].rule == "exact-alias"
    assert result.matches["HOLE_ID"].confidence == 1.0


def test_canonical_names_match_themselves():
    cols = ["HOLE_ID", "SAMPLE_ID", "FROM_DEPTH", "TO_DEPTH"]
    result = resolve_aliases(cols)
    for canonical in cols:
        assert result.matches[canonical].raw == canonical


def test_unmapped_columns_are_listed():
    cols = ["HOLE_ID", "FROM_DEPTH", "TO_DEPTH", "Au_ppm", "Cu_pct"]
    result = resolve_aliases(cols)
    assert "Au_ppm" in result.unmapped
    assert "Cu_pct" in result.unmapped


def test_only_required_metadata_is_mandatory():
    # SAMPLE_ID is optional now; absence shouldn't appear in missing_required.
    cols = ["HOLE_ID", "FROM_DEPTH", "TO_DEPTH", "Au_ppm"]
    result = resolve_aliases(cols)
    assert result.missing_required == []
    assert "SAMPLE_ID" not in result.matches


def test_missing_required_metadata_is_reported():
    cols = ["HOLE_ID", "Au_ppm"]
    result = resolve_aliases(cols)
    assert "FROM_DEPTH" in result.missing_required
    assert "TO_DEPTH" in result.missing_required
    assert "SAMPLE_ID" not in result.missing_required


def test_ambiguous_metadata_is_collected():
    # Both candidates exact-alias for HOLE_ID at confidence 1.0 -> ambiguous.
    cols = ["BHID", "DH_ID", "FROM_DEPTH", "TO_DEPTH"]
    result = resolve_aliases(cols)
    assert "HOLE_ID" in result.ambiguous
    raws = [m.raw for m in result.ambiguous["HOLE_ID"]]
    assert set(raws) == {"BHID", "DH_ID"}
    assert "HOLE_ID" not in result.matches


def test_case_insensitive_alias_match():
    result = resolve_aliases(["holeid", "from", "to"])
    assert result.matches["HOLE_ID"].raw == "holeid"
    assert result.matches["FROM_DEPTH"].raw == "from"
