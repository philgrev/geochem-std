"""End-to-end pipeline tests."""

from __future__ import annotations

import math

import pandas as pd
import pytest

from geochem_std.config import Config
from geochem_std.pipeline import GeochemStdError, run_pipeline


def _write_csv(tmp_path, rows: list[dict]) -> str:
    path = tmp_path / "in.csv"
    pd.DataFrame(rows).to_csv(path, index=False)
    return str(path)


def test_acceptance_basic_standardisation(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {
                "BHID": "DH001",
                "From_m": 0.0,
                "To_m": 1.0,
                "Au_ppb": "500",
                "Cu_pct": "0.25",
            },
            {
                "BHID": "DH001",
                "From_m": 1.0,
                "To_m": 2.0,
                "Au_ppb": "<10",
                "Cu_pct": "NA",
            },
        ],
    )
    out = tmp_path / "out.csv"
    report_path = tmp_path / "report.md"

    df, report = run_pipeline(
        src, output_path=out, report_path=report_path, config=Config()
    )

    for col in ("HOLE_ID", "FROM_DEPTH", "TO_DEPTH"):
        assert col in df.columns
    assert "SAMPLE_ID" not in df.columns  # not present in input, optional now

    assert df["Au_ppm"].iloc[0] == pytest.approx(0.5)
    assert df["Cu_ppm"].iloc[0] == pytest.approx(2500.0)
    assert math.isnan(df["Au_ppm"].iloc[1])
    assert math.isnan(df["Cu_ppm"].iloc[1])

    assert out.exists()
    assert report_path.exists()
    assert "GeoChem-std run report" in report_path.read_text()


def test_sample_id_passthrough_when_present(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {
                "HOLE_ID": "H1",
                "SAMPLE_NO": "S1",
                "FROM_DEPTH": 0,
                "TO_DEPTH": 1,
                "Au_ppm": "1.0",
            },
        ],
    )
    df, report = run_pipeline(src)
    assert "SAMPLE_ID" in df.columns
    assert df["SAMPLE_ID"].iloc[0] == "S1"


def test_unrecognised_columns_pass_through(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {
                "BHID": "H1",
                "From_m": 0,
                "To_m": 1,
                "Au_ppm": "1.0",
                "lithology": "BIF",
                "comments": "ok",
            },
        ],
    )
    df, report = run_pipeline(src)
    assert "lithology" in df.columns
    assert "comments" in df.columns
    assert df["lithology"].iloc[0] == "BIF"
    assert "lithology" in report.passthrough_columns
    assert "comments" in report.passthrough_columns


def test_acceptance_oxide_to_element(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {"HOLE_ID": "H1", "FROM_DEPTH": 0, "TO_DEPTH": 1, "SiO2_pct": "50.0"},
        ],
    )
    df, report = run_pipeline(src)

    assert "Si_ppm" in df.columns
    assert df["Si_ppm"].iloc[0] == pytest.approx(50.0 * 1e4 * 0.4674, rel=1e-3)
    assert any(ao.is_oxide_derived for ao in report.analyte_outputs)


def test_duplicate_target_without_resolver_fails(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {
                "HOLE_ID": "H1",
                "FROM_DEPTH": 0,
                "TO_DEPTH": 1,
                "Fe_pct": "5.0",
                "Fe2O3_pct": "7.0",
            },
        ],
    )
    with pytest.raises(GeochemStdError) as exc:
        run_pipeline(src)
    assert "Fe_ppm" in str(exc.value)


def test_duplicate_target_resolver_picks_one(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {
                "HOLE_ID": "H1",
                "FROM_DEPTH": 0,
                "TO_DEPTH": 1,
                "Fe_pct": "5.0",
                "Fe2O3_pct": "7.0",
            },
        ],
    )

    def pick_direct(target, candidates, context):
        assert target == "Fe_ppm"
        assert context == "analyte target"
        return "Fe_pct"

    df, report = run_pipeline(src, resolver=pick_direct)
    # 5% as elemental Fe -> 50000 ppm
    assert df["Fe_ppm"].iloc[0] == pytest.approx(50000.0)
    assert "Fe_pct" not in report.passthrough_columns
    assert "Fe2O3_pct" in report.passthrough_columns


def test_ambiguous_metadata_resolver(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {
                "BHID": "H1",
                "DH_ID": "alt-H1",
                "FROM_DEPTH": 0,
                "TO_DEPTH": 1,
                "Au_ppm": "1.0",
            },
        ],
    )

    def pick_bhid(target, candidates, context):
        assert target == "HOLE_ID"
        assert context == "metadata field"
        assert set(candidates) == {"BHID", "DH_ID"}
        return "BHID"

    df, _ = run_pipeline(src, resolver=pick_bhid)
    assert df["HOLE_ID"].iloc[0] == "H1"


def test_ambiguous_required_metadata_without_resolver_fails(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {
                "BHID": "H1",
                "DH_ID": "alt",
                "FROM_DEPTH": 0,
                "TO_DEPTH": 1,
                "Au_ppm": "1.0",
            },
        ],
    )
    with pytest.raises(GeochemStdError):
        run_pipeline(src)


def test_acceptance_half_min_imputation(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {"HOLE_ID": "H1", "FROM_DEPTH": 0, "TO_DEPTH": 1, "Au_ppm": "10"},
            {"HOLE_ID": "H1", "FROM_DEPTH": 1, "TO_DEPTH": 2, "Au_ppm": "20"},
            {"HOLE_ID": "H1", "FROM_DEPTH": 2, "TO_DEPTH": 3, "Au_ppm": "<0.01"},
        ],
    )
    df, _ = run_pipeline(src, config=Config(bdl_policy="half-min"))
    assert df["Au_ppm"].iloc[2] == pytest.approx(5.0)


def test_missing_required_metadata_fails(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {"HOLE_ID": "H1", "Au_ppm": "1.0"},  # missing FROM_DEPTH, TO_DEPTH
        ],
    )
    with pytest.raises(GeochemStdError):
        run_pipeline(src)


def test_unknown_unit_falls_back_with_warning(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {"HOLE_ID": "H1", "FROM_DEPTH": 0, "TO_DEPTH": 1, "Au": "0.5"},
        ],
    )
    df, report = run_pipeline(src)
    assert "Au" in report.unresolved_units
    assert df["Au_ppm"].iloc[0] == pytest.approx(0.5)


def test_output_column_order(tmp_path):
    src = _write_csv(
        tmp_path,
        [
            {
                "BHID": "H1",
                "Sample": "S1",
                "From_m": 0,
                "To_m": 1,
                "Au_ppm": "1.0",
                "Cu_ppm": "2.0",
                "lithology": "BIF",
            },
        ],
    )
    df, _ = run_pipeline(src)
    assert list(df.columns) == [
        "HOLE_ID",
        "SAMPLE_ID",
        "FROM_DEPTH",
        "TO_DEPTH",
        "Au_ppm",
        "Cu_ppm",
        "lithology",
    ]
