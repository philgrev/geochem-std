"""Unit inference and conversion to canonical ppm."""

from __future__ import annotations

# Multiplicative factors to convert ``value`` from key-unit into ppm.
_TO_PPM: dict[str, float] = {
    "ppm": 1.0,
    "ppb": 1e-3,
    "pct": 1e4,
    "%": 1e4,
}


def conversion_factor_to_ppm(unit: str) -> float:
    """Multiplicative factor from ``unit`` to ppm.

    Raises:
        KeyError: When the unit is not supported.
    """
    key = unit.strip().lower()
    if key not in _TO_PPM:
        raise KeyError(f"Unsupported unit: {unit!r}")
    return _TO_PPM[key]


def is_known_unit(unit: str | None) -> bool:
    if unit is None:
        return False
    return unit.strip().lower() in _TO_PPM
