"""Stoichiometric oxide-to-element conversion factors.

The factor is the mass fraction of the element within the oxide, computed from
standard atomic weights. To convert an oxide concentration (in any consistent
mass-based unit, e.g. ppm or %) to its elemental concentration, multiply by the
factor.
"""

from __future__ import annotations

from dataclasses import dataclass

# Standard atomic weights (IUPAC 2021), rounded to 3dp where pragmatic.
_ATOMIC_WEIGHTS: dict[str, float] = {
    "O": 15.999,
    "Si": 28.085,
    "Al": 26.982,
    "Fe": 55.845,
    "Ti": 47.867,
    "Mg": 24.305,
    "Ca": 40.078,
    "K": 39.098,
    "Na": 22.990,
    "Mn": 54.938,
    "P": 30.974,
    "Cr": 51.996,
    "S": 32.06,
    "Ba": 137.327,
    "Sr": 87.62,
}


def _factor(element: str, x: int, y: int) -> float:
    """Mass fraction of ``element`` in a M_xO_y oxide."""
    em = _ATOMIC_WEIGHTS[element]
    om = _ATOMIC_WEIGHTS["O"]
    return (x * em) / (x * em + y * om)


@dataclass(frozen=True, slots=True)
class OxideConversion:
    """Description of how to convert an oxide to elemental mass."""

    oxide: str
    element: str
    factor: float


OXIDE_FACTORS: dict[str, OxideConversion] = {
    "SiO2": OxideConversion("SiO2", "Si", _factor("Si", 1, 2)),
    "Al2O3": OxideConversion("Al2O3", "Al", _factor("Al", 2, 3)),
    "Fe2O3": OxideConversion("Fe2O3", "Fe", _factor("Fe", 2, 3)),
    "FeO": OxideConversion("FeO", "Fe", _factor("Fe", 1, 1)),
    "TiO2": OxideConversion("TiO2", "Ti", _factor("Ti", 1, 2)),
    "MgO": OxideConversion("MgO", "Mg", _factor("Mg", 1, 1)),
    "CaO": OxideConversion("CaO", "Ca", _factor("Ca", 1, 1)),
    "K2O": OxideConversion("K2O", "K", _factor("K", 2, 1)),
    "Na2O": OxideConversion("Na2O", "Na", _factor("Na", 2, 1)),
    "MnO": OxideConversion("MnO", "Mn", _factor("Mn", 1, 1)),
    "P2O5": OxideConversion("P2O5", "P", _factor("P", 2, 5)),
    "Cr2O3": OxideConversion("Cr2O3", "Cr", _factor("Cr", 2, 3)),
    "BaO": OxideConversion("BaO", "Ba", _factor("Ba", 1, 1)),
    "SrO": OxideConversion("SrO", "Sr", _factor("Sr", 1, 1)),
}


def oxide_to_element_factor(oxide: str) -> float:
    """Return the mass-fraction factor for an oxide formula."""
    if oxide not in OXIDE_FACTORS:
        raise KeyError(f"Unknown oxide: {oxide!r}")
    return OXIDE_FACTORS[oxide].factor
