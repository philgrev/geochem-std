"""Markdown report generation for a pipeline run."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

from geochem_std.aliases import AliasResolution
from geochem_std.analytes import AnalyteParse
from geochem_std.validation import ColumnDiagnostic, IntervalIssue


@dataclass(slots=True)
class AnalyteOutput:
    """Provenance for one canonical output analyte."""

    canonical_name: str  # e.g. "Au_ppm" or "Si_ppm"
    target_element: str  # e.g. "Au" or "Si"
    source_column: str
    source_species: str  # element symbol or oxide formula
    is_oxide_derived: bool
    source_unit: str | None  # inferred unit, may be None
    unit_conversion_factor: float  # source-unit -> ppm
    oxide_factor: float | None  # element mass fraction within oxide; None if elemental
    diagnostic: ColumnDiagnostic


@dataclass(slots=True)
class RunReport:
    """Complete run state — consumed by the markdown formatter."""

    input_path: Path
    output_path: Path | None
    n_rows: int
    n_input_columns: int
    encoding: str
    delimiter: str
    bdl_policy: str
    alias_resolution: AliasResolution
    parsed_analytes: dict[str, AnalyteParse]
    analyte_outputs: list[AnalyteOutput]
    interval_issues: list[IntervalIssue]
    duplicate_targets: dict[str, list[str]]  # canonical -> source columns
    unresolved_units: list[str]  # raw columns where unit could not be inferred
    passthrough_columns: list[str]  # columns kept verbatim in the output
    problematic_rows: pd.DataFrame = field(default_factory=pd.DataFrame)
    fatal_errors: list[str] = field(default_factory=list)


def _table(headers: list[str], rows: list[list[str]]) -> list[str]:
    if not rows:
        return ["_(none)_", ""]
    out = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for r in rows:
        out.append("| " + " | ".join(r) + " |")
    out.append("")
    return out


def format_markdown(report: RunReport) -> str:
    """Render the run state as a Markdown report."""
    lines: list[str] = []
    lines.append("# GeoChem-std run report")
    lines.append("")
    lines.append(f"- Input: `{report.input_path}`")
    if report.output_path is not None:
        lines.append(f"- Output CSV: `{report.output_path}`")
    lines.append(f"- Rows: {report.n_rows}")
    lines.append(f"- Input columns: {report.n_input_columns}")
    lines.append(f"- Encoding: `{report.encoding}`")
    lines.append(f"- Delimiter: `{report.delimiter!r}`")
    lines.append(f"- BDL policy: `{report.bdl_policy}`")
    lines.append("")

    if report.fatal_errors:
        lines.append("## Fatal errors")
        for err in report.fatal_errors:
            lines.append(f"- {err}")
        lines.append("")

    lines.append("## Metadata header mappings")
    rows = []
    for canonical, match in sorted(report.alias_resolution.matches.items()):
        rows.append(
            [canonical, f"`{match.raw}`", match.rule, f"{match.confidence:.2f}"]
        )
    lines.extend(_table(["Canonical", "Source", "Rule", "Confidence"], rows))

    if report.alias_resolution.missing_required:
        lines.append("### Missing required metadata")
        for c in report.alias_resolution.missing_required:
            lines.append(f"- `{c}` could not be resolved from any source column")
        lines.append("")

    if report.alias_resolution.ambiguous:
        lines.append("### Unresolved metadata ambiguity")
        for canonical, candidates in report.alias_resolution.ambiguous.items():
            quoted = ", ".join(f"`{m.raw}`" for m in candidates)
            lines.append(f"- `{canonical}` candidates: {quoted}")
        lines.append("")

    if report.alias_resolution.rejected:
        lines.append("### Ambiguous metadata candidates (rejected)")
        rows = []
        for m in report.alias_resolution.rejected:
            rows.append([m.canonical, f"`{m.raw}`", m.rule, f"{m.confidence:.2f}"])
        lines.extend(_table(["Canonical", "Source", "Rule", "Confidence"], rows))

    lines.append("## Analyte conversions")
    rows = []
    for ao in report.analyte_outputs:
        rows.append(
            [
                ao.canonical_name,
                f"`{ao.source_column}`",
                ao.source_species,
                "oxide" if ao.is_oxide_derived else "element",
                ao.source_unit or "_unknown_",
                f"{ao.unit_conversion_factor:g}",
                f"{ao.oxide_factor:.4f}" if ao.oxide_factor is not None else "—",
            ]
        )
    lines.extend(
        _table(
            [
                "Canonical",
                "Source",
                "Species",
                "Type",
                "Source unit",
                "Unit→ppm",
                "Oxide factor",
            ],
            rows,
        )
    )

    if report.unresolved_units:
        lines.append("### Unresolved units")
        for col in report.unresolved_units:
            lines.append(f"- `{col}` — unit could not be inferred from header")
        lines.append("")

    if report.duplicate_targets:
        lines.append("### Duplicate analyte targets (FAIL — manual review required)")
        for canonical, sources in report.duplicate_targets.items():
            quoted = ", ".join(f"`{s}`" for s in sources)
            lines.append(f"- `{canonical}` derived from multiple sources: {quoted}")
        lines.append("")

    lines.append("## Nullity and data quality")
    rows = []
    for ao in report.analyte_outputs:
        d = ao.diagnostic
        rows.append(
            [
                ao.canonical_name,
                str(d.n_total),
                str(d.n_ok),
                str(d.n_missing),
                str(d.n_bdl),
                str(d.n_invalid),
                f"{d.null_fraction:.2%}",
                f"{d.bdl_fraction:.2%}",
            ]
        )
    lines.extend(
        _table(
            ["Column", "Total", "OK", "Missing", "BDL", "Invalid", "Null %", "BDL %"],
            rows,
        )
    )

    if report.interval_issues:
        lines.append("### Suspicious intervals (TO_DEPTH < FROM_DEPTH)")
        rows = [
            [str(i.row_index), str(i.from_value), str(i.to_value)]
            for i in report.interval_issues[:25]
        ]
        lines.extend(_table(["Row", "FROM_DEPTH", "TO_DEPTH"], rows))
        if len(report.interval_issues) > 25:
            lines.append(f"_…and {len(report.interval_issues) - 25} more rows_")
            lines.append("")

    if report.passthrough_columns:
        lines.append("## Pass-through columns")
        lines.append(
            "These columns were kept in the output untouched (not metadata, "
            "not analytes):"
        )
        for col in report.passthrough_columns:
            lines.append(f"- `{col}`")
        lines.append("")

    if not report.problematic_rows.empty:
        lines.append("## Problematic row preview")
        preview = report.problematic_rows.head(10).to_csv(index=False).strip()
        lines.append("```")
        lines.append(preview)
        lines.append("```")
        lines.append("")

    lines.append("## Output schema")
    output_columns: list[str] = ["HOLE_ID", "FROM_DEPTH", "TO_DEPTH"]
    if "SAMPLE_ID" in report.alias_resolution.matches:
        output_columns.insert(1, "SAMPLE_ID")
    output_columns.extend(ao.canonical_name for ao in report.analyte_outputs)
    output_columns.extend(report.passthrough_columns)
    for col in output_columns:
        lines.append(f"- `{col}`")
    lines.append("")

    return "\n".join(lines) + "\n"
