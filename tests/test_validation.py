"""Tests for nullity / BDL / numeric parsing."""

from __future__ import annotations

import math

import pandas as pd

from geochem_std.config import Config
from geochem_std.validation import (
    apply_bdl_policy,
    diagnose,
    find_interval_issues,
    parse_numeric_column,
)


def test_parse_numeric_classifies_states():
    series = pd.Series(["1.0", "", "NA", "BDL", "<0.01", "-0.5", "abc", "5"])
    parsed = parse_numeric_column(series, Config())

    assert list(parsed.flags) == [
        "ok",
        "missing",
        "missing",
        "bdl",
        "bdl",
        "bdl",
        "invalid",
        "ok",
    ]
    assert parsed.numeric.iloc[0] == 1.0
    assert math.isnan(parsed.numeric.iloc[3])  # BDL string -> no numeric
    assert parsed.bdl_dl.iloc[4] == 0.01  # qualifier preserved
    assert parsed.bdl_dl.iloc[5] == 0.5  # negative magnitude preserved


def test_diagnose_counts():
    series = pd.Series(["1", "NA", "<0.01", "abc"])
    parsed = parse_numeric_column(series, Config())
    d = diagnose("col", parsed)
    assert d.n_total == 4
    assert d.n_ok == 1
    assert d.n_missing == 1
    assert d.n_bdl == 1
    assert d.n_invalid == 1


def test_half_min_policy_imputes_bdl():
    series = pd.Series(["10", "20", "<0.01", "30"])
    cfg = Config(bdl_policy="half-min")
    parsed = parse_numeric_column(series, cfg)
    out = apply_bdl_policy(parsed, cfg)
    assert out.iloc[2] == 5.0  # half of min positive (10)


def test_preserve_policy_leaves_bdl_nan():
    series = pd.Series(["10", "<0.01"])
    cfg = Config(bdl_policy="preserve")
    parsed = parse_numeric_column(series, cfg)
    out = apply_bdl_policy(parsed, cfg)
    assert math.isnan(out.iloc[1])


def test_interval_issues_flagged():
    f = pd.Series([0.0, 5.0, 10.0])
    t = pd.Series([1.0, 4.0, 11.0])  # row 1 has TO < FROM
    issues = find_interval_issues(f, t)
    assert len(issues) == 1
    assert issues[0].row_index == 1
