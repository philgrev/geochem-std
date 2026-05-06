"""Tests for analyte header parsing."""

from __future__ import annotations

from geochem_std.analytes import parse_analyte


def test_simple_element():
    p = parse_analyte("Au")
    assert p is not None
    assert p.species == "Au"
    assert not p.is_oxide
    assert p.target_element == "Au"
    assert p.unit_hint is None


def test_element_with_unit():
    p = parse_analyte("Au_ppm")
    assert p is not None
    assert p.species == "Au"
    assert p.unit_hint == "ppm"


def test_element_uppercase_with_ppb():
    p = parse_analyte("AU_PPB")
    assert p is not None
    assert p.species == "Au"
    assert p.unit_hint == "ppb"


def test_oxide_with_pct():
    p = parse_analyte("SiO2_pct")
    assert p is not None
    assert p.species == "SiO2"
    assert p.is_oxide
    assert p.target_element == "Si"
    assert p.unit_hint == "pct"


def test_messy_method_prefix():
    p = parse_analyte("MEMS61-ZR_BEST_ppm")
    assert p is not None
    assert p.species == "Zr"
    assert p.target_element == "Zr"
    assert p.unit_hint == "ppm"
    assert "MEMS61" in p.suffix_tokens


def test_lab_suffix_kept():
    p = parse_analyte("Cu_ppm_lab")
    assert p is not None
    assert p.species == "Cu"
    assert p.unit_hint == "ppm"


def test_non_analyte_returns_none():
    assert parse_analyte("HOLE_ID") is None
    assert parse_analyte("comments") is None


def test_best_token_not_treated_as_analyte():
    # "BEST" looks short but is not an element.
    p = parse_analyte("BEST_ppm")
    assert p is None
