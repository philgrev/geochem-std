"""Header alias matching for canonical metadata fields."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable

from geochem_std.schema import CANONICAL_METADATA, REQUIRED_METADATA

_ALIASES: dict[str, tuple[str, ...]] = {
    "HOLE_ID": (
        "hole_id",
        "holeid",
        "hole id",
        "hole",
        "bhid",
        "bh_id",
        "drillhole",
        "drill_hole",
        "dhid",
        "dh_id",
        "drillholeid",
    ),
    "SAMPLE_ID": (
        "sample_id",
        "sampleid",
        "sample id",
        "sample",
        "sampleno",
        "sample_no",
        "sample_number",
        "sampnum",
        "samp_id",
        "lab_id",
        "labid",
    ),
    "FROM_DEPTH": (
        "from_depth",
        "from",
        "from_m",
        "depth_from",
        "fromdepth",
        "depthfrom",
        "from_meters",
        "fromm",
        "start_depth",
        "depth_start",
    ),
    "TO_DEPTH": (
        "to_depth",
        "to",
        "to_m",
        "depth_to",
        "todepth",
        "depthto",
        "to_meters",
        "tom",
        "end_depth",
        "depth_end",
    ),
}


_TOKEN_RE = re.compile(r"[^a-z0-9]+")


def _normalise(raw: str) -> str:
    """Lowercase, strip non-alphanumerics, collapse to a single token."""
    return _TOKEN_RE.sub("", raw.strip().lower())


_ALIAS_LOOKUP: dict[str, str] = {
    _normalise(alias): canonical
    for canonical, aliases in _ALIASES.items()
    for alias in aliases
}


@dataclass(slots=True)
class AliasMatch:
    """Mapping from a raw column name to a canonical metadata field."""

    raw: str
    canonical: str
    confidence: float
    rule: str


@dataclass(slots=True)
class AliasResolution:
    """All header→canonical decisions for a single CSV.

    ``ambiguous`` collects canonicals where two or more candidates tied at the
    top score; the pipeline then consults a resolver to pick one.
    """

    matches: dict[str, AliasMatch] = field(default_factory=dict)
    ambiguous: dict[str, list[AliasMatch]] = field(default_factory=dict)
    rejected: list[AliasMatch] = field(default_factory=list)
    unmapped: list[str] = field(default_factory=list)
    missing_required: list[str] = field(default_factory=list)


def _candidates_for(raw: str) -> list[tuple[str, float, str]]:
    """Return (canonical, confidence, rule) candidates for a raw header."""
    norm = _normalise(raw)
    if not norm:
        return []

    out: list[tuple[str, float, str]] = []
    if norm in _ALIAS_LOOKUP:
        out.append((_ALIAS_LOOKUP[norm], 1.0, "exact-alias"))
        return out

    for canonical in CANONICAL_METADATA:
        canonical_norm = _normalise(canonical)
        if norm == canonical_norm:
            out.append((canonical, 1.0, "exact-canonical"))
            return out

    for alias_norm, canonical in _ALIAS_LOOKUP.items():
        if alias_norm and (alias_norm in norm or norm in alias_norm):
            ratio = min(len(alias_norm), len(norm)) / max(len(alias_norm), len(norm))
            out.append((canonical, 0.5 + 0.4 * ratio, "substring"))

    return out


def resolve_aliases(
    columns: Iterable[str],
    *,
    review_threshold: float = 0.5,
) -> AliasResolution:
    """Resolve raw column names to canonical metadata fields.

    Per-canonical, the highest-confidence candidate above ``review_threshold``
    wins. If two or more candidates tie at the top score the canonical is
    moved to ``ambiguous`` for the pipeline (and ultimately the user) to
    resolve. ``missing_required`` only counts canonicals from
    :data:`REQUIRED_METADATA` so optional fields like ``SAMPLE_ID`` simply go
    unmapped without flagging.
    """
    columns = list(columns)
    by_canonical: dict[str, list[AliasMatch]] = {c: [] for c in CANONICAL_METADATA}
    unmapped: list[str] = []

    for raw in columns:
        cands = _candidates_for(raw)
        if not cands:
            unmapped.append(raw)
            continue

        cands.sort(key=lambda c: c[1], reverse=True)
        canonical, conf, rule = cands[0]
        if conf < review_threshold:
            unmapped.append(raw)
            continue

        by_canonical[canonical].append(
            AliasMatch(raw=raw, canonical=canonical, confidence=conf, rule=rule)
        )

    matches: dict[str, AliasMatch] = {}
    ambiguous: dict[str, list[AliasMatch]] = {}
    rejected: list[AliasMatch] = []
    missing_required: list[str] = []

    for canonical, candidates in by_canonical.items():
        if not candidates:
            if canonical in REQUIRED_METADATA:
                missing_required.append(canonical)
            continue
        candidates.sort(key=lambda m: m.confidence, reverse=True)
        top = candidates[0]
        tied = [m for m in candidates if m.confidence == top.confidence]
        if len(tied) > 1:
            ambiguous[canonical] = tied
            rejected.extend(c for c in candidates if c not in tied)
            continue
        matches[canonical] = top
        rejected.extend(candidates[1:])

    return AliasResolution(
        matches=matches,
        ambiguous=ambiguous,
        rejected=rejected,
        unmapped=unmapped,
        missing_required=missing_required,
    )
