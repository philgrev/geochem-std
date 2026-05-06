"""Parse messy analyte column headers into structured tokens."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

from geochem_std.oxides import OXIDE_FACTORS

# Periodic table symbols up through U, plus a handful commonly found in assays.
_ELEMENT_SYMBOLS: tuple[str, ...] = (
    "H",
    "He",
    "Li",
    "Be",
    "B",
    "C",
    "N",
    "O",
    "F",
    "Ne",
    "Na",
    "Mg",
    "Al",
    "Si",
    "P",
    "S",
    "Cl",
    "Ar",
    "K",
    "Ca",
    "Sc",
    "Ti",
    "V",
    "Cr",
    "Mn",
    "Fe",
    "Co",
    "Ni",
    "Cu",
    "Zn",
    "Ga",
    "Ge",
    "As",
    "Se",
    "Br",
    "Kr",
    "Rb",
    "Sr",
    "Y",
    "Zr",
    "Nb",
    "Mo",
    "Tc",
    "Ru",
    "Rh",
    "Pd",
    "Ag",
    "Cd",
    "In",
    "Sn",
    "Sb",
    "Te",
    "I",
    "Xe",
    "Cs",
    "Ba",
    "La",
    "Ce",
    "Pr",
    "Nd",
    "Pm",
    "Sm",
    "Eu",
    "Gd",
    "Tb",
    "Dy",
    "Ho",
    "Er",
    "Tm",
    "Yb",
    "Lu",
    "Hf",
    "Ta",
    "W",
    "Re",
    "Os",
    "Ir",
    "Pt",
    "Au",
    "Hg",
    "Tl",
    "Pb",
    "Bi",
    "Po",
    "At",
    "Rn",
    "Fr",
    "Ra",
    "Ac",
    "Th",
    "Pa",
    "U",
)

# Tokens here will not be confused with analytes even though they parse as element-like.
_NON_ANALYTE_TOKENS: frozenset[str] = frozenset(
    {
        "BEST",
        "LAB",
        "METHOD",
        "DUP",
        "DUPLICATE",
        "ORIG",
        "ORIGINAL",
        "REP",
        "REPEAT",
        "REL",
        "FINAL",
    }
)

# Token splitter: anything that isn't alnum or % becomes a separator.
_TOKEN_RE = re.compile(r"[A-Za-z0-9%]+")

_ELEMENT_LOOKUP: dict[str, str] = {sym.lower(): sym for sym in _ELEMENT_SYMBOLS}
_OXIDE_LOOKUP: dict[str, str] = {oxide.lower(): oxide for oxide in OXIDE_FACTORS}


def _tokenize(raw: str) -> list[str]:
    return _TOKEN_RE.findall(raw)


@dataclass(slots=True)
class AnalyteParse:
    """Parsed view of a single analyte column header."""

    raw: str
    species: str  # canonical element or oxide formula, e.g. "Au" or "SiO2"
    is_oxide: bool
    target_element: str  # element after oxide-to-element conversion
    unit_hint: str | None  # e.g. "ppm", "ppb", "pct"; None if absent
    suffix_tokens: tuple[str, ...]  # leftover tokens (lab, method, BEST, ...)


_UNIT_TOKEN_MAP: dict[str, str] = {
    "ppm": "ppm",
    "ppb": "ppb",
    "pct": "pct",
    "percent": "pct",
    "%": "pct",
    "wt%": "pct",
    "wtpct": "pct",
    "ppmw": "ppm",
}


def _classify_unit(token: str) -> str | None:
    return _UNIT_TOKEN_MAP.get(token.lower())


def _classify_species(token: str) -> tuple[str, bool] | None:
    """Return (canonical_form, is_oxide) for an element/oxide token."""
    key = token.lower()
    if key in _OXIDE_LOOKUP:
        return _OXIDE_LOOKUP[key], True
    if token.upper() in _NON_ANALYTE_TOKENS:
        return None
    if key in _ELEMENT_LOOKUP:
        return _ELEMENT_LOOKUP[key], False
    return None


def parse_analyte(raw: str) -> AnalyteParse | None:
    """Parse a single column header.

    Returns ``None`` if no element or oxide species is found.
    """
    tokens = _tokenize(raw)
    if not tokens:
        return None

    unit_hint: str | None = None
    unit_index: int | None = None
    species: str | None = None
    is_oxide: bool = False
    species_index: int | None = None

    # Prefer oxide species over single-element interpretation (longer / more specific).
    for i, tok in enumerate(tokens):
        if i == species_index:
            continue
        match = _classify_species(tok)
        if match is None:
            continue
        canonical, is_ox = match
        if species is None or (is_ox and not is_oxide):
            species = canonical
            is_oxide = is_ox
            species_index = i
            if is_ox:
                break

    if species is None:
        return None

    for i, tok in enumerate(tokens):
        if i == species_index:
            continue
        unit = _classify_unit(tok)
        if unit is not None:
            unit_hint = unit
            unit_index = i
            break

    suffix = tuple(
        tok for i, tok in enumerate(tokens) if i != species_index and i != unit_index
    )

    target_element = OXIDE_FACTORS[species].element if is_oxide else species

    return AnalyteParse(
        raw=raw,
        species=species,
        is_oxide=is_oxide,
        target_element=target_element,
        unit_hint=unit_hint,
        suffix_tokens=suffix,
    )


def parse_analytes(columns: Iterable[str]) -> dict[str, AnalyteParse]:
    """Parse every header that looks like an analyte. Skip the rest silently."""
    result: dict[str, AnalyteParse] = {}
    for col in columns:
        parsed = parse_analyte(col)
        if parsed is not None:
            result[col] = parsed
    return result
