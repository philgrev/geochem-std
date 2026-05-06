# Product Requirements Document

## GeoChem-std

Geochemical standardisation package for raw assay CSV ingestion and normalisation.

Note on reconstruction:
- This PRD is reconstructed from the recoverable session history and current repo state.
- Recovered directly from history: the scope narrowed to CSV-only ingestion, standardising headers and values, null checking, markdown reporting, smart unit conversion from column names, oxide-to-element conversion, and a preference for strong automation with a human in the loop.
- Inferred here: the concrete module boundaries, workflow stages, acceptance criteria, and implementation phases.

## 1. Product Summary

The product is a Python package that ingests raw geochemical assay CSV files from mining and exploration workflows and produces a standardised output dataset plus a human-readable markdown report.

The first version is deliberately narrower than a general-purpose ingestion platform. It will:
- accept CSV files only
- infer and standardise important field names
- identify and normalise analyte units from column names
- convert oxide assays to elemental concentrations where appropriate
- detect nullity and data quality issues
- distinguish missing analyses from below-detection-limit analyses
- generate a markdown report for review
- preserve enough provenance for a human to verify what happened

The product should be highly automated, but not opaque. A geologist, geochemist, or data scientist should be able to inspect what was inferred, what was changed, what was dropped, and what needs manual confirmation.

## 2. Problem Statement

Geochemical datasets typically arrive as inconsistent vendor or client CSV exports. Common issues include:
- inconsistent header names for key identifiers and interval fields
- analyte columns encoded with mixed naming conventions
- embedded unit hints such as `%`, `_pct`, `ppb`, `ppm`
- varying null tokens and censored-value conventions
- analytes supplied as oxides instead of elemental values
- datasets that are usable only after tedious manual cleanup

This slows downstream workflows such as domaining, clustering, lithology classification, and alteration modelling. It also creates avoidable reproducibility and quality risks because the cleaning logic often lives in ad hoc notebooks and analyst memory.

## 3. Product Goal

Create a robust, auditable preprocessing tool that takes raw geochemical CSV inputs and emits:
- a standardised CSV ready for downstream analytics
- a markdown report summarising the transformations, assumptions, warnings, and unresolved issues

The system should reduce manual cleanup time substantially while retaining enough transparency for domain review.

## 4. Target Users

- Applied geoscientists working with drillhole and assay tables
- Data scientists building geochemical clustering or classification workflows
- Technical analysts standardising client assay deliveries

## 5. Core User Jobs

1. I want to load a messy assay CSV and get back a consistent table with standard field names.
2. I want analyte columns converted into consistent elemental `ppm` values where possible.
3. I want to know what the tool inferred versus what it could not determine confidently.
4. I want a markdown report I can inspect, archive, and share.
5. I want edge cases surfaced explicitly instead of silently mangling the data.

## 6. Scope

### In Scope For V1

- Single-file CSV ingestion
- Detection of source columns for core metadata fields such as:
  - `HOLE_ID`
  - `SAMPLE_ID`
  - `FROM_DEPTH`
  - `TO_DEPTH`
- Standardisation of analyte column names to canonical elemental outputs
- Unit inference from column names and header patterns
- Unit conversion into a canonical output unit
- Oxide-to-element stoichiometric conversion
- Null and missing-value handling
- Per-column diagnostics and warnings
- Markdown summary report generation
- Human-reviewable confidence flags and unresolved mappings

### Explicitly Out of Scope For V1

- XLSX, LAS, database, or API ingestion
- Automatic OCR or extraction from PDFs
- Full lithology or alteration modelling workflows
- Multi-table relational joins across collar, survey, lithology, and assays
- Interactive UI beyond command-line execution and markdown outputs
- LLM-dependent core transformations

## 7. Guiding Product Principles

- Automation first, silent guesswork never
- Standardise aggressively when confidence is high
- Preserve provenance for every important transformation
- Prefer deterministic rules over opaque heuristics
- Human review should be fast, not mandatory for every row
- Reports are first-class outputs, not debug artifacts

## 8. Functional Requirements

### 8.1 Input Handling

The system shall:
- accept a CSV file path as input
- detect delimiter, encoding, and header row with reasonable defaults
- load the file without requiring prior schema knowledge
- preserve original column names in metadata

### 8.2 Header Standardisation

The system shall map raw columns onto canonical names using rule-based matching.

Canonical metadata fields should include at minimum:
- `HOLE_ID`
- `SAMPLE_ID`
- `FROM_DEPTH`
- `TO_DEPTH`

Matching should account for:
- case differences
- whitespace, punctuation, and separator differences
- common aliases such as `holeid`, `hole_id`, `bhid`, `from`, `from_m`, `depth_from`

The system shall:
- assign a confidence score or confidence class to each mapping
- mark ambiguous mappings for review
- report unmapped columns

### 8.3 Analyte Recognition

The system shall identify analyte columns from raw headers.

Supported patterns should include examples like:
- `Au`                  # gold assay, unknown unit
- `Au_ppm`              # gold assay in ppm
- `AU_PPB`              # gold assay in ppb
- `Fe_pct`              # iron percent
- `SiO2_pct`            # silica percent
- `Cu_ppm_lab`          # copper in ppm
- `Zr_ppm_BEST`         # zirconium in ppm
- `MEMS61-ZR_BEST_ppm`  # zirconium from MEMS61 analysis in ppm

The recogniser should separate:
- analyte identity
- whether the token represents an element or oxide
- unit hint
- non-semantic suffixes such as lab, method, duplicate tags where feasible

### 8.4 Unit Inference and Standardisation

Recovered requirement:
- the system must detect units from column names, especially `%`, `_pct`, `ppb`, and `ppm`

The system shall:
- infer source units from header patterns
- standardise outputs to canonical elemental `ppm`
- support at minimum:
  - `ppm`
  - `ppb`
  - percent representations such as `%`, `pct`, `_pct`

Initial conversion rules:
- `ppm` -> `ppm`: unchanged
- `ppb` -> `ppm`: divide by 1000
- `%` / `pct` -> `ppm`: multiply by 10,000

The system shall:
- record the inferred source unit
- record the applied conversion factor
- warn when unit inference is uncertain or absent

### 8.5 Oxide Conversion

Recovered requirement:
- when analytes are supplied as elemental oxides, convert them to elemental `ppm` using stoichiometric conversion

The system shall:
- recognise common oxide forms such as `Fe2O3`, `FeO`, `SiO2`, `Al2O3`, `TiO2`, `MgO`, `CaO`, `K2O`, `Na2O`, `MnO`, `P2O5`
- convert oxide concentration to elemental concentration using fixed stoichiometric factors
- then convert the resulting elemental concentration into canonical `ppm`

Example:
- `SiO2_pct` should become elemental `Si_ppm`

The system shall also:
- document which stoichiometric factor was used
- state whether an elemental output was derived from an oxide rather than directly measured
- avoid merging oxide-derived and directly measured elemental columns without an explicit policy

Initial policy recommendation:
- keep provenance for both source and derived values
- if both direct elemental and oxide-derived values exist for the same target element, prefer direct elemental values by default and report the conflict

### 8.6 Nullity and Data Quality Checks

Recovered requirement:
- the system should check for nullity and produce a report

The system shall identify:
- missing required metadata fields
- missing values in key identifier and interval columns
- null-like tokens such as empty string, `NA`, `N/A`, `NULL`, `-999`, `-99`, and configurable equivalents
- below-detection-limit values encoded as negative numeric values, strings such as `BDL`, or qualifier-prefixed values such as `<0.01`
- columns with high null fractions
- duplicate canonical mappings
- impossible or suspicious intervals such as `TO_DEPTH < FROM_DEPTH`
- non-numeric values in numeric analyte columns after parsing

The system shall treat missing analysis and below-detection-limit analysis as distinct states.

The system shall:
- warn when below-detection-limit values are detected
- support a configurable below-detection-limit policy
- support at minimum:
  - preserve as flagged values without numeric imputation
  - impute to half the smallest non-negative observed value for that analyte
- record which below-detection-limit policy was applied
- record which raw values were interpreted as below detection limit

### 8.7 Outputs

The system shall output:
- a standardised CSV
- a markdown report

The standardised CSV should contain:
- canonical metadata columns
- standardised elemental analyte columns in `ppm`
- optional provenance columns if configured

The markdown report should contain:
- input file metadata
- detected schema summary
- header mappings and confidence
- unit inference summary
- oxide conversions performed
- nullity and quality warnings
- compact previews of problematic rows
- unresolved ambiguities
- output schema summary

### 8.8 Human-in-the-Loop Review

Recovered requirement:
- human in loop is desirable, but the workflow should stay highly automated

The system shall support review without blocking the basic run.

V1 review mechanism:
- produce explicit warnings and ambiguity sections in markdown
- emit a machine-readable review artifact later if needed, but markdown is the primary review object for V1

V1 may optionally include:
- a threshold where low-confidence mappings are excluded unless overridden
- a strict mode where duplicate analyte sources for the same canonical target fail the run for manual review

## 9. Non-Functional Requirements

- Deterministic outputs for the same input and config
- Clear auditability of all inferred transformations
- Extensible rules for aliases, units, null tokens, and oxide factors
- Suitable for local use in notebooks, scripts, and batch preprocessing
- Reasonable performance on typical assay tables with tens of thousands to low millions of rows, assuming CSV fits in memory for V1

## 10. Proposed Workflow

1. Load raw CSV.
2. Normalise raw header tokens for matching.
3. Detect canonical metadata fields.
4. Detect analyte columns and parse element/oxide/unit hints.
5. Convert numeric values into standard elemental `ppm`.
6. Run validation and nullity checks.
7. Build output dataframe.
8. Write standardised CSV.
9. Write markdown report.

## 11. Data Transformation Policy

### Canonical Representation

The preferred V1 canonical output is:
- metadata fields in fixed uppercase names
- analytes in elemental form
- analytes expressed in `ppm`
- analyte names in chemical case such as `Au_ppm`, `Fe_ppm`, `Si_ppm`

Examples:
- `Au_ppb` -> `Au_ppm`
- `Fe_pct` -> `Fe_ppm`
- `SiO2_pct` -> `Si_ppm`

### Provenance Requirements

For each output analyte, the system should be able to recover:
- original source column
- inferred source unit
- whether the source was oxide or elemental
- conversion rule applied
- whether the source value was direct, missing, or below detection limit

## 12. Error Handling

The product should distinguish between:
- fatal errors: unreadable CSV, no data rows, no header row, impossible parsing state
- recoverable warnings: uncertain unit, ambiguous header mapping, partial nullity, duplicate candidate columns

The system should fail loudly when the output would be misleading, especially if:
- required core fields cannot be identified at all
- multiple source columns map equally to the same required canonical field without resolution
- multiple analyte source columns map to the same canonical target without an explicit manual resolution policy

## 13. Success Criteria

The product is successful if it:
- reduces manual standardisation effort for typical assay CSVs
- correctly standardises the majority of expected metadata and analyte columns on first pass
- makes unit and oxide handling explicit and reproducible
- produces reports that let a domain user review results quickly

## 14. Acceptance Criteria For V1

1. Given a CSV with common alias headers for sample metadata, the tool maps them to canonical names and reports the mapping.
2. Given analyte columns with `ppm`, `ppb`, `%`, or `pct` suffixes, the tool converts them to canonical elemental `ppm`.
3. Given common oxide headers such as `SiO2_pct`, the tool derives elemental outputs such as `Si_ppm` using stoichiometric conversion.
4. Given missing values and common null tokens, the tool quantifies and reports nullity.
5. Given below-detection-limit values such as negative assays, `BDL`, or `<0.01`, the tool distinguishes them from missing values, reports them, and applies the configured policy.
6. Given duplicate analyte source columns for the same canonical output, the tool fails for manual review rather than silently choosing one.
7. Given ambiguous or unmapped columns, the tool flags them in the markdown report rather than silently assigning them.
8. The run produces both a standardised CSV and a markdown report.

## 15. Recommended V1 Package Structure

This section is inferred, not directly recovered.

```text
src/geochem_std/
  cli.py
  io.py
  schema.py
  aliases.py
  analytes.py
  units.py
  oxides.py
  validation.py
  reporting.py
  pipeline.py
  config.py
tests/
  test_aliases.py
  test_units.py
  test_oxides.py
  test_pipeline.py
```

Module responsibilities:
- `io.py`: CSV loading and basic parse options
- `aliases.py`: header alias matching for metadata fields
- `analytes.py`: analyte and header token parsing
- `units.py`: unit inference and numeric conversion
- `oxides.py`: stoichiometric factors and oxide conversion
- `validation.py`: nullity, schema, and interval checks
- `reporting.py`: markdown report generation
- `pipeline.py`: end-to-end orchestration
- `config.py`: runtime options such as null-token and below-detection-limit policies

## 16. Development Tooling

This section reflects the current repository development setup as documented in `dev_environment.md` and `pyproject.toml`.

The development environment should assume:
- `uv` as the package and environment manager
- a VS Code Dev Container workflow as the primary reproducible local setup
- Jupyter availability for notebook-based exploration and API testing
- `ruff` for linting and formatting
- `ty` for static type checking
- `pre-commit` for automated local quality gates before commits

Current repo tooling baseline:
- `pyproject.toml` defines the distributable package as `geochem-std`
- the package metadata currently allows Python `>=3.12`
- the documented dev environment installs and uses Python 3.13 inside the container
- the standard container interpreter path is `/home/vscode/.venv/bin/python`
- the build backend is `uv_build`

Development workflow expectations:
- contributors should be able to clone the repo, reopen it in the Dev Container, and start working without manual interpreter setup
- `uv sync` should reproduce the local environment from `pyproject.toml` and `uv.lock`
- notebook users inside the dev environment should be able to run `.ipynb` files without extra kernel setup
- code quality checks should run consistently in local development and CI using the same commands

Required development commands should include:

```bash
uv sync
uv run ruff check .
uv run ruff format .
uv run ty
uv run pre-commit run --all-files
```

Tooling details to preserve during implementation:
- `ruff` is the formatter and linter of record
- `ty` should check the `src` tree and continue to exclude `tests`
- `pre-commit` should remain the mechanism for running local code quality hooks
- Jupyter support should remain installed because notebook execution is a first-class use case for this product
- the repo should stay compatible with the existing Dev Container feature set, including GitHub CLI and Docker-based onboarding

Implementation note:
- the repo currently signals Python 3.13 as the default development runtime but `>=3.12` as the package compatibility floor; this should remain explicit and intentional during development

## 17. Recommended Execution Modes

This section is inferred, but consistent with the recovered product direction and notebook use case.

### CLI

Example:

```bash
uv run python -m geochem_std \
  --input data/raw/client_assays.csv \
  --output data/standardised/client_assays_standardised.csv \
  --report docs/client_assays_report.md \
  --bdl-policy half-min
```

Expected CLI behaviour:
- log run progress, warnings, and review failures to console
- write the standardised CSV and markdown report
- fail for manual review when duplicate analyte sources map to the same canonical target

Optional later flags:
- `--config`
- `--strict`
- `--write-provenance-columns`
- `--review-threshold`

V1 CLI flags should include:
- `--input`
- `--output`
- `--report`
- `--bdl-policy` with values such as `preserve` and `half-min`
- `--null-tokens` or equivalent config-driven override

### Notebook And Python API

The package shall support direct use from notebooks and scripts without requiring shell execution.

Example:

```python
from geochem_std.pipeline import run_pipeline

clean_df, run_report = run_pipeline(
    input_path="data/raw/client_assays.csv",
    report_path="docs/client_assays_report.md",
    bdl_policy="half-min",
    log_level="INFO",
)

clean_df.head()
```

Expected notebook behaviour:
- accept a CSV path on disk
- return a clean pandas dataframe ready for downstream analysis
- emit logging information and warnings to console
- optionally write the markdown report when a report path is provided
- return structured run metadata or diagnostics alongside the dataframe

## 18. Risks

- Header inference may overfit early sample files if alias rules are too narrow
- Unit inference from headers alone can fail when naming conventions are poor
- Oxide conversion policy can create confusion if direct and derived elemental values coexist
- Below-detection-limit handling can materially affect downstream statistics if the configured policy is misunderstood
- Null token conventions vary strongly across clients and labs
- Some datasets will encode assay qualifiers that still need a richer policy than simple numeric coercion

## 19. Finalised Product Decisions

The following decisions are confirmed for V1:

1. The only mandatory metadata fields are the core four: `HOLE_ID`, `SAMPLE_ID`, `FROM_DEPTH`, and `TO_DEPTH`.
2. Canonical analyte names shall use chemical case such as `Au_ppm`.
3. If multiple analyte source columns map to the same canonical target, the run shall fail for manual review rather than merge or rank them automatically.
4. Below-detection-limit values are in scope for V1. The system shall detect negative numeric values, strings such as `BDL`, and qualifier-prefixed values such as `<0.01`, warn on them, distinguish them from missing values, and support configurable handling including imputation to half the smallest non-negative observed value.
5. The markdown report shall include a compact preview of problematic rows.
6. The package name for development is `geochem_std`.

## 20. Suggested Delivery Plan

### Phase 1

- Define canonical schema
- Implement alias dictionaries for key metadata fields
- Implement analyte header parser
- Implement unit conversion to elemental `ppm`

### Phase 2

- Implement oxide conversion library
- Implement validation and nullity checks
- Generate markdown reporting

### Phase 3

- Add configurable alias and null token registries
- Add stricter review thresholds and better ambiguity handling
- Expand tests with real client-style fixtures

## 21. Short Reconstruction Summary

The strongest recovered signals from the lost session were:
- start broad, then simplify hard
- focus on CSV only
- make the product about standardisation and reporting
- support smart unit conversion from messy headers
- support oxide-to-element conversion
- keep a human review loop, but make the workflow mostly automated

That is the center of gravity of this PRD.
