"""Per-column nullity / BDL / numeric parsing and interval checks."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from geochem_std.config import Config

# Strings beginning with these are treated as BDL with a numeric detection limit.
_BDL_QUALIFIER_RE = re.compile(r"^\s*<\s*([0-9]*\.?[0-9]+(?:[eE][+-]?\d+)?)\s*$")


@dataclass(slots=True)
class ParsedColumn:
    """Result of parsing a single string-typed column into numeric form."""

    numeric: pd.Series  # float, NaN where not a usable number
    bdl_dl: pd.Series  # detection limit (NaN unless cell was BDL)
    flags: pd.Series  # categorical: "ok" / "missing" / "bdl" / "invalid"
    invalid_examples: list[str] = field(default_factory=list)
    bdl_examples: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ColumnDiagnostic:
    column: str
    n_total: int
    n_ok: int
    n_missing: int
    n_bdl: int
    n_invalid: int

    @property
    def null_fraction(self) -> float:
        return self.n_missing / self.n_total if self.n_total else 0.0

    @property
    def bdl_fraction(self) -> float:
        return self.n_bdl / self.n_total if self.n_total else 0.0


@dataclass(slots=True)
class IntervalIssue:
    row_index: int
    from_value: float | None
    to_value: float | None


def parse_numeric_column(series: pd.Series, config: Config) -> ParsedColumn:
    """Parse a string-typed series into numeric, with missing / BDL / invalid flags."""
    n = len(series)
    numeric = np.full(n, np.nan, dtype=float)
    bdl_dl = np.full(n, np.nan, dtype=float)
    flags = np.empty(n, dtype=object)
    invalid_examples: list[str] = []
    bdl_examples: list[str] = []

    for i, raw_value in enumerate(series.to_list()):
        text = "" if raw_value is None else str(raw_value).strip()

        if config.is_null_token(text):
            flags[i] = "missing"
            continue

        if config.is_bdl_token(text):
            flags[i] = "bdl"
            if len(bdl_examples) < 5:
                bdl_examples.append(text)
            continue

        m = _BDL_QUALIFIER_RE.match(text)
        if m is not None:
            flags[i] = "bdl"
            bdl_dl[i] = float(m.group(1))
            if len(bdl_examples) < 5:
                bdl_examples.append(text)
            continue

        try:
            value = float(text)
        except ValueError:
            flags[i] = "invalid"
            if len(invalid_examples) < 5:
                invalid_examples.append(text)
            continue

        if value < 0:
            flags[i] = "bdl"
            bdl_dl[i] = abs(value)
            if len(bdl_examples) < 5:
                bdl_examples.append(text)
            continue

        numeric[i] = value
        flags[i] = "ok"

    return ParsedColumn(
        numeric=pd.Series(numeric, index=series.index, dtype=float),
        bdl_dl=pd.Series(bdl_dl, index=series.index, dtype=float),
        flags=pd.Series(flags, index=series.index, dtype=object),
        invalid_examples=invalid_examples,
        bdl_examples=bdl_examples,
    )


def diagnose(column_name: str, parsed: ParsedColumn) -> ColumnDiagnostic:
    counts = parsed.flags.value_counts()
    return ColumnDiagnostic(
        column=column_name,
        n_total=len(parsed.flags),
        n_ok=int(counts.get("ok", 0)),
        n_missing=int(counts.get("missing", 0)),
        n_bdl=int(counts.get("bdl", 0)),
        n_invalid=int(counts.get("invalid", 0)),
    )


def apply_bdl_policy(parsed: ParsedColumn, config: Config) -> pd.Series:
    """Return the numeric series after applying the configured BDL policy.

    ``preserve`` leaves BDL cells as NaN; the caller can still inspect
    ``parsed.flags``. ``half-min`` substitutes half the smallest positive
    observation, but only where a BDL flag was set.
    """
    if config.bdl_policy == "preserve":
        return parsed.numeric.copy()

    if config.bdl_policy == "half-min":
        observed = parsed.numeric.dropna()
        positive = observed[observed > 0]
        if positive.empty:
            return parsed.numeric.copy()
        substitute = float(positive.min()) / 2.0
        out = parsed.numeric.copy()
        bdl_mask = parsed.flags == "bdl"
        out = out.mask(bdl_mask, substitute)
        return out

    raise ValueError(f"Unknown BDL policy: {config.bdl_policy!r}")


def find_interval_issues(
    from_series: pd.Series | None, to_series: pd.Series | None
) -> list[IntervalIssue]:
    """Flag rows where TO_DEPTH < FROM_DEPTH (both numeric, both present)."""
    if from_series is None or to_series is None:
        return []

    issues: list[IntervalIssue] = []
    f_num = pd.to_numeric(from_series, errors="coerce")
    t_num = pd.to_numeric(to_series, errors="coerce")
    bad = (t_num < f_num) & f_num.notna() & t_num.notna()
    for idx in bad[bad].index:
        issues.append(
            IntervalIssue(
                row_index=int(idx),
                from_value=float(f_num.loc[idx]),
                to_value=float(t_num.loc[idx]),
            )
        )
    return issues
