"""Streamlit front-end for geochem-std.

Run with::

    uv run streamlit run app.py
"""

from __future__ import annotations

import tempfile
from collections import defaultdict
from pathlib import Path

import streamlit as st

from geochem_std import Config, run_pipeline
from geochem_std.aliases import resolve_aliases
from geochem_std.analytes import parse_analytes
from geochem_std.config import DEFAULT_NULL_TOKENS
from geochem_std.io import load_csv
from geochem_std.pipeline import GeochemStdError
from geochem_std.reporting import format_markdown


def _canonical_name(element: str) -> str:
    return f"{element}_ppm"


st.set_page_config(page_title="GeoChem-std", layout="wide")
st.title("GeoChem-std")
st.caption("Drop a raw assay CSV; download a standardised CSV and a Markdown report.")

with st.sidebar:
    st.header("Run options")
    bdl_policy = st.selectbox(
        "BDL policy",
        ["preserve", "half-min"],
        help=(
            "preserve: keep below-detection-limit cells as missing. "
            "half-min: substitute half the smallest positive observation."
        ),
    )
    extra_null_tokens = st.text_input(
        "Extra null tokens (comma-separated)",
        value="",
        help="Additional strings to treat as missing, on top of the defaults.",
    )
    strict = st.checkbox(
        "Strict mode",
        value=False,
        help="Fail when any unit cannot be inferred.",
    )

uploaded = st.file_uploader("Drop a raw assay CSV", type=["csv"])
if uploaded is None:
    st.info("Drop a CSV to begin.")
    st.stop()

# Persist upload to disk so the loader (which takes a path) can read it.
with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="wb") as tmp:
    tmp.write(uploaded.getvalue())
    tmp_path = Path(tmp.name)

try:
    loaded = load_csv(tmp_path)
except (ValueError, FileNotFoundError) as exc:
    st.error(f"Could not read CSV: {exc}")
    st.stop()

st.success(
    f"Loaded {len(loaded.df):,} rows × {len(loaded.df.columns)} columns "
    f"(encoding `{loaded.encoding}`, delimiter `{loaded.delimiter!r}`)."
)
with st.expander("Preview raw input"):
    st.dataframe(loaded.df.head(50), use_container_width=True)

# Detect ambiguities up-front so we can surface radio selectors.
aliases = resolve_aliases(loaded.df.columns)
metadata_cols = {m.raw for m in aliases.matches.values()}
parsed = parse_analytes([c for c in loaded.df.columns if c not in metadata_cols])
by_canonical: dict[str, list[str]] = defaultdict(list)
for raw, p in parsed.items():
    by_canonical[_canonical_name(p.target_element)].append(raw)
analyte_duplicates = {k: v for k, v in by_canonical.items() if len(v) > 1}

decisions: dict[tuple[str, str], str] = {}
if aliases.ambiguous or analyte_duplicates:
    st.subheader("Resolve ambiguous columns")
    if aliases.ambiguous:
        st.markdown("**Metadata fields** — multiple candidates tied for the same canonical name.")
        for canonical, candidates in aliases.ambiguous.items():
            choice = st.radio(
                f"Which column should map to `{canonical}`?",
                [m.raw for m in candidates],
                key=f"meta_{canonical}",
                horizontal=True,
            )
            decisions[("metadata field", canonical)] = choice
    if analyte_duplicates:
        st.markdown("**Analyte targets** — multiple sources would collapse onto the same canonical analyte.")
        for canonical, sources in analyte_duplicates.items():
            choice = st.radio(
                f"Multiple sources map to `{canonical}` — pick one to keep:",
                sources,
                key=f"analyte_{canonical}",
                horizontal=True,
            )
            decisions[("analyte target", canonical)] = choice


def resolver(target: str, candidates: list[str], context: str) -> str | None:
    return decisions.get((context, target))


config_kwargs: dict = {"bdl_policy": bdl_policy, "strict": strict}
if extra_null_tokens.strip():
    extra = frozenset(
        t.strip().lower() for t in extra_null_tokens.split(",") if t.strip()
    )
    config_kwargs["null_tokens"] = DEFAULT_NULL_TOKENS | extra
config = Config(**config_kwargs)

try:
    df, report = run_pipeline(tmp_path, config=config, resolver=resolver)
except GeochemStdError as exc:
    st.error(f"Run failed: {exc}")
    st.stop()

st.subheader("Standardised output")
left, right = st.columns([3, 1])
with left:
    st.dataframe(df.head(100), use_container_width=True)
with right:
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    md_text = format_markdown(report)
    base = Path(uploaded.name).stem
    st.download_button(
        "Download CSV",
        csv_bytes,
        file_name=f"{base}_standardised.csv",
        mime="text/csv",
        use_container_width=True,
    )
    st.download_button(
        "Download report",
        md_text.encode("utf-8"),
        file_name=f"{base}_report.md",
        mime="text/markdown",
        use_container_width=True,
    )
    st.metric("Rows", f"{report.n_rows:,}")
    st.metric("Analytes", len(report.analyte_outputs))
    st.metric("Pass-through", len(report.passthrough_columns))
    st.metric("Interval issues", len(report.interval_issues))

if report.unresolved_units:
    st.warning(
        "Units could not be inferred for: "
        + ", ".join(f"`{c}`" for c in report.unresolved_units)
    )

with st.expander("Full Markdown report"):
    st.markdown(md_text)
