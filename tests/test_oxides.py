"""Tests for oxide stoichiometric conversion factors."""

from __future__ import annotations

import pytest

from geochem_std.oxides import OXIDE_FACTORS, oxide_to_element_factor


def test_sio2_factor_to_si():
    factor = oxide_to_element_factor("SiO2")
    assert factor == pytest.approx(0.4674, abs=5e-4)


def test_fe2o3_factor_to_fe():
    factor = oxide_to_element_factor("Fe2O3")
    assert factor == pytest.approx(0.6994, abs=5e-4)


def test_feo_factor_higher_than_fe2o3():
    assert oxide_to_element_factor("FeO") > oxide_to_element_factor("Fe2O3")


def test_k2o_factor_to_k():
    factor = oxide_to_element_factor("K2O")
    assert factor == pytest.approx(0.8302, abs=5e-4)


def test_unknown_oxide_raises():
    with pytest.raises(KeyError):
        oxide_to_element_factor("ZrO2")


def test_oxide_targets_use_periodic_symbols():
    targets = {OXIDE_FACTORS[k].element for k in OXIDE_FACTORS}
    assert "Si" in targets
    assert "Al" in targets
    assert "Fe" in targets
    assert "K" in targets
