"""Runtime configuration for the geochem-std pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

BdlPolicy = Literal["preserve", "half-min"]

DEFAULT_NULL_TOKENS: frozenset[str] = frozenset(
    {"", "na", "n/a", "null", "none", "nan", "-", "-999", "-99", "-9999"}
)

DEFAULT_BDL_TOKENS: frozenset[str] = frozenset({"bdl", "<dl", "b.d.l."})


@dataclass(slots=True)
class Config:
    """User-facing options for a pipeline run.

    Attributes:
        bdl_policy: How to handle below-detection-limit values.
            ``preserve`` keeps the row as missing but flags it; ``half-min``
            substitutes half the smallest non-negative observed value.
        null_tokens: Strings (case-insensitive) treated as missing.
        bdl_tokens: Strings (case-insensitive) treated as below detection limit.
        write_provenance_columns: Emit per-analyte provenance metadata in CSV.
        strict: Treat low-confidence header mappings and unresolved duplicates
            as fatal rather than just warnings.
        review_threshold: Confidence below this drops a metadata mapping.
    """

    bdl_policy: BdlPolicy = "preserve"
    null_tokens: frozenset[str] = field(default_factory=lambda: DEFAULT_NULL_TOKENS)
    bdl_tokens: frozenset[str] = field(default_factory=lambda: DEFAULT_BDL_TOKENS)
    write_provenance_columns: bool = False
    strict: bool = False
    review_threshold: float = 0.5

    def is_null_token(self, value: str) -> bool:
        return value.strip().lower() in self.null_tokens

    def is_bdl_token(self, value: str) -> bool:
        return value.strip().lower() in self.bdl_tokens
