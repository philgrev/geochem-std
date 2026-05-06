"""Command-line entry point for geochem-std."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from geochem_std.config import Config
from geochem_std.pipeline import GeochemStdError, run_pipeline
from geochem_std.resolver import fail_resolver, interactive_resolver


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="geochem-std",
        description="Standardise raw geochemical assay CSVs.",
    )
    parser.add_argument("--input", required=True, type=Path, help="Path to input CSV")
    parser.add_argument(
        "--output", type=Path, default=None, help="Path for the standardised CSV"
    )
    parser.add_argument(
        "--report", type=Path, default=None, help="Path for the Markdown run report"
    )
    parser.add_argument(
        "--bdl-policy",
        choices=["preserve", "half-min"],
        default="preserve",
        help="How to handle below-detection-limit values",
    )
    parser.add_argument(
        "--null-tokens",
        default=None,
        help="Comma-separated additional null tokens",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail when units cannot be inferred or columns cannot be recognised",
    )
    parser.add_argument(
        "--write-provenance-columns",
        action="store_true",
        help="Include provenance columns alongside canonical analytes (reserved)",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        help="Logging level (DEBUG, INFO, WARNING, ERROR)",
    )
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="Never prompt; fail on any column ambiguity",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=args.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    log = logging.getLogger("geochem_std")

    config = Config(
        bdl_policy=args.bdl_policy,
        strict=args.strict,
        write_provenance_columns=args.write_provenance_columns,
    )
    if args.null_tokens:
        extra = {t.strip().lower() for t in args.null_tokens.split(",") if t.strip()}
        config.null_tokens = config.null_tokens | extra

    if args.non_interactive or not sys.stdin.isatty():
        resolver = fail_resolver
    else:
        resolver = interactive_resolver

    try:
        df, report = run_pipeline(
            input_path=args.input,
            output_path=args.output,
            report_path=args.report,
            config=config,
            resolver=resolver,
        )
    except GeochemStdError as exc:
        log.error("Run failed for manual review: %s", exc)
        return 2
    except (FileNotFoundError, ValueError) as exc:
        log.error("Could not process input: %s", exc)
        return 1

    log.info(
        "Standardised %d rows × %d columns (%d analytes).",
        len(df),
        df.shape[1],
        len(report.analyte_outputs),
    )
    if report.unresolved_units:
        log.warning(
            "Unresolved units in %d column(s); see report.",
            len(report.unresolved_units),
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
