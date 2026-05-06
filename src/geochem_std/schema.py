"""Canonical schema for geochem-std outputs."""

from __future__ import annotations

REQUIRED_METADATA: tuple[str, ...] = (
    "HOLE_ID",
    "FROM_DEPTH",
    "TO_DEPTH",
)

OPTIONAL_METADATA: tuple[str, ...] = ("SAMPLE_ID",)

CANONICAL_METADATA: tuple[str, ...] = REQUIRED_METADATA + OPTIONAL_METADATA

CANONICAL_OUTPUT_UNIT = "ppm"
