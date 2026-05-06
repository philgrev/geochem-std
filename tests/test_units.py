"""Tests for unit conversion to canonical ppm."""

from __future__ import annotations

import pytest

from geochem_std.units import conversion_factor_to_ppm, is_known_unit


def test_ppm_passthrough():
    assert conversion_factor_to_ppm("ppm") == 1.0


def test_ppb_to_ppm():
    assert conversion_factor_to_ppm("ppb") == pytest.approx(1e-3)


def test_pct_to_ppm():
    assert conversion_factor_to_ppm("pct") == pytest.approx(1e4)
    assert conversion_factor_to_ppm("%") == pytest.approx(1e4)


def test_case_insensitive():
    assert conversion_factor_to_ppm("PPM") == 1.0
    assert conversion_factor_to_ppm("PPB") == pytest.approx(1e-3)


def test_unknown_unit_raises():
    with pytest.raises(KeyError):
        conversion_factor_to_ppm("kg/m3")


def test_is_known_unit():
    assert is_known_unit("ppm")
    assert is_known_unit("PCT")
    assert not is_known_unit("nope")
    assert not is_known_unit(None)
