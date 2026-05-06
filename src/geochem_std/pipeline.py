"""End-to-end orchestration for the geochem-std pipeline."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import pandas as pd

from geochem_std.aliases import AliasMatch, resolve_aliases
from geochem_std.analytes import parse_analytes
from geochem_std.config import Config
from geochem_std.io import load_csv
from geochem_std.oxides import OXIDE_FACTORS
from geochem_std.reporting import AnalyteOutput, RunReport, format_markdown
from geochem_std.resolver import Resolver, fail_resolver
from geochem_std.schema import (
    CANONICAL_OUTPUT_UNIT,
    OPTIONAL_METADATA,
    REQUIRED_METADATA,
)
from geochem_std.units import conversion_factor_to_ppm
from geochem_std.validation import (
    apply_bdl_policy,
    diagnose,
    find_interval_issues,
    parse_numeric_column,
)


class GeochemStdError(RuntimeError):
    """Raised for fatal pipeline conditions surfaced for manual review."""


def _canonical_analyte_name(target_element: str) -> str:
    return f"{target_element}_{CANONICAL_OUTPUT_UNIT}"


def _resolve_metadata_ambiguities(
    aliases,
    resolver: Resolver,
    fatal_errors: list[str],
) -> None:
    """Mutate ``aliases`` in place: ask the resolver for each ambiguous field."""
    if not aliases.ambiguous:
        return
    unresolved: dict[str, list[AliasMatch]] = {}
    for canonical, candidates in aliases.ambiguous.items():
        choice = resolver(canonical, [m.raw for m in candidates], "metadata field")
        if choice is None:
            unresolved[canonical] = candidates
            continue
        chosen = next(m for m in candidates if m.raw == choice)
        aliases.matches[canonical] = chosen
        aliases.rejected.extend(m for m in candidates if m.raw != choice)
    aliases.ambiguous = unresolved
    for canonical in unresolved:
        if canonical in REQUIRED_METADATA:
            fatal_errors.append(
                f"Ambiguous required metadata column for {canonical}: "
                + ", ".join(m.raw for m in unresolved[canonical])
            )


def _resolve_duplicate_analytes(
    by_canonical: dict[str, list[str]],
    resolver: Resolver,
    fatal_errors: list[str],
) -> dict[str, list[str]]:
    """Reduce duplicates to a single source via resolver.

    Returns the unresolved duplicates (kept for the report); fatal errors are
    appended for any the resolver declined to pick.
    """
    unresolved: dict[str, list[str]] = {}
    for canonical, sources in list(by_canonical.items()):
        if len(sources) <= 1:
            continue
        choice = resolver(canonical, sources, "analyte target")
        if choice is None or choice not in sources:
            unresolved[canonical] = sources
            fatal_errors.append(
                f"Multiple source columns map to {canonical}: {', '.join(sources)}"
            )
            continue
        by_canonical[canonical] = [choice]
    return unresolved


def run_pipeline(
    input_path: str | Path,
    *,
    output_path: str | Path | None = None,
    report_path: str | Path | None = None,
    config: Config | None = None,
    resolver: Resolver | None = None,
) -> tuple[pd.DataFrame, RunReport]:
    """Run the full standardisation pipeline.

    Returns the standardised dataframe and a structured ``RunReport``. Writes
    the standardised CSV when ``output_path`` is provided, and the Markdown
    report when ``report_path`` is provided.

    Args:
        resolver: Called when two or more raw columns compete for the same
            canonical target — for ambiguous metadata aliases or for analyte
            sources that would collapse onto the same element. Receives
            ``(target, candidates, context)`` and returns the chosen raw
            column name (or ``None`` to fail). Defaults to ``fail_resolver``
            so non-interactive callers preserve the legacy fail-loud
            behaviour.

    Raises:
        GeochemStdError: When a required metadata column cannot be resolved,
            or when duplicate analyte sources are not resolved by the user,
            or when ``config.strict`` upgrades a recoverable warning to an
            error.
    """
    cfg = config or Config()
    pick = resolver or fail_resolver

    loaded = load_csv(input_path)
    df = loaded.df
    n_rows = len(df)

    aliases = resolve_aliases(df.columns, review_threshold=cfg.review_threshold)
    fatal_errors: list[str] = []

    _resolve_metadata_ambiguities(aliases, pick, fatal_errors)

    metadata_source_columns = {m.raw for m in aliases.matches.values()}

    if aliases.missing_required:
        fatal_errors.append(
            "Missing required metadata column(s): "
            + ", ".join(aliases.missing_required)
        )

    analyte_columns = [c for c in df.columns if c not in metadata_source_columns]
    parsed_analytes = parse_analytes(analyte_columns)

    by_canonical: dict[str, list[str]] = defaultdict(list)
    for raw_col, parse in parsed_analytes.items():
        by_canonical[_canonical_analyte_name(parse.target_element)].append(raw_col)

    duplicate_targets = _resolve_duplicate_analytes(by_canonical, pick, fatal_errors)
    chosen_analyte_sources = {sources[0] for sources in by_canonical.values()}

    passthrough_columns = [
        c
        for c in df.columns
        if c not in metadata_source_columns and c not in chosen_analyte_sources
    ]
    unresolved_units: list[str] = []

    analyte_outputs: list[AnalyteOutput] = []
    output_data: dict[str, pd.Series] = {}
    problematic_indices: set[int] = set()

    for canonical, sources in by_canonical.items():
        source = sources[0]
        parse = parsed_analytes[source]

        unit = parse.unit_hint
        if unit is None:
            unresolved_units.append(source)
            unit = "pct" if parse.is_oxide else "ppm"

        unit_factor = conversion_factor_to_ppm(unit)
        oxide_factor = OXIDE_FACTORS[parse.species].factor if parse.is_oxide else None

        parsed = parse_numeric_column(df[source], cfg)
        bdl_applied = apply_bdl_policy(parsed, cfg)

        scaled = bdl_applied * unit_factor
        if oxide_factor is not None:
            scaled = scaled * oxide_factor

        output_data[canonical] = scaled
        diagnostic = diagnose(source, parsed)

        problematic_indices.update(
            parsed.flags.index[parsed.flags == "invalid"].tolist()
        )

        analyte_outputs.append(
            AnalyteOutput(
                canonical_name=canonical,
                target_element=parse.target_element,
                source_column=source,
                source_species=parse.species,
                is_oxide_derived=parse.is_oxide,
                source_unit=parse.unit_hint,
                unit_conversion_factor=unit_factor,
                oxide_factor=oxide_factor,
                diagnostic=diagnostic,
            )
        )

    analyte_outputs.sort(key=lambda ao: ao.canonical_name)

    output_df = pd.DataFrame(index=df.index)
    metadata_order = ("HOLE_ID", "SAMPLE_ID", "FROM_DEPTH", "TO_DEPTH")
    for canonical_meta in metadata_order:
        is_required = canonical_meta in REQUIRED_METADATA
        is_optional = canonical_meta in OPTIONAL_METADATA
        if not (is_required or is_optional):
            continue
        if canonical_meta in aliases.matches:
            raw = aliases.matches[canonical_meta].raw
            if canonical_meta in {"FROM_DEPTH", "TO_DEPTH"}:
                output_df[canonical_meta] = pd.to_numeric(df[raw], errors="coerce")
            else:
                output_df[canonical_meta] = df[raw].astype(str)
        elif is_required:
            output_df[canonical_meta] = pd.NA

    for ao in analyte_outputs:
        output_df[ao.canonical_name] = output_data[ao.canonical_name]

    for col in passthrough_columns:
        output_df[col] = df[col]

    interval_issues = find_interval_issues(
        output_df.get("FROM_DEPTH"), output_df.get("TO_DEPTH")
    )
    problematic_indices.update(i.row_index for i in interval_issues)

    problematic_rows = (
        df.loc[sorted(problematic_indices)] if problematic_indices else pd.DataFrame()
    )

    report = RunReport(
        input_path=loaded.path,
        output_path=Path(output_path) if output_path else None,
        n_rows=n_rows,
        n_input_columns=len(loaded.original_columns),
        encoding=loaded.encoding,
        delimiter=loaded.delimiter,
        bdl_policy=cfg.bdl_policy,
        alias_resolution=aliases,
        parsed_analytes=parsed_analytes,
        analyte_outputs=analyte_outputs,
        interval_issues=interval_issues,
        duplicate_targets=duplicate_targets,
        unresolved_units=unresolved_units,
        passthrough_columns=passthrough_columns,
        problematic_rows=problematic_rows,
        fatal_errors=fatal_errors,
    )

    if report_path is not None:
        Path(report_path).write_text(format_markdown(report), encoding="utf-8")

    if cfg.strict and (unresolved_units or passthrough_columns):
        fatal_errors.append(
            "Strict mode: unresolved units or unrecognised columns are not allowed."
        )

    if fatal_errors:
        raise GeochemStdError("; ".join(fatal_errors))

    if output_path is not None:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        output_df.to_csv(output_path, index=False)

    return output_df, report
