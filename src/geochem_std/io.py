"""CSV input handling: encoding detection, delimiter sniffing, header parse."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

_ENCODINGS_TO_TRY: tuple[str, ...] = ("utf-8-sig", "utf-8", "cp1252", "latin-1")
_DELIMITER_CANDIDATES: str = ",;\t|"


@dataclass(slots=True)
class LoadedCsv:
    """Result of loading a raw CSV file."""

    path: Path
    df: pd.DataFrame
    encoding: str
    delimiter: str
    original_columns: list[str]


def _sniff(sample: str) -> str:
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=_DELIMITER_CANDIDATES)
        return dialect.delimiter
    except csv.Error:
        return ","


def _read_text_sample(path: Path, encoding: str, n_bytes: int = 8192) -> str:
    with path.open("r", encoding=encoding, newline="") as fh:
        return fh.read(n_bytes)


def load_csv(path: str | Path) -> LoadedCsv:
    """Load a CSV file, detecting encoding and delimiter.

    Raises:
        FileNotFoundError: When ``path`` does not exist.
        ValueError: When the file is empty or has no header row.
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"CSV not found: {p}")

    last_err: Exception | None = None
    for encoding in _ENCODINGS_TO_TRY:
        try:
            sample = _read_text_sample(p, encoding)
            break
        except UnicodeDecodeError as exc:
            last_err = exc
            continue
    else:
        raise ValueError(
            f"Could not decode {p} with any of {_ENCODINGS_TO_TRY}"
        ) from last_err

    if not sample.strip():
        raise ValueError(f"CSV is empty: {p}")

    delimiter = _sniff(sample)
    df = pd.read_csv(
        p, sep=delimiter, encoding=encoding, dtype=str, keep_default_na=False
    )

    if df.shape[0] == 0:
        raise ValueError(f"CSV has no data rows: {p}")
    if df.shape[1] == 0:
        raise ValueError(f"CSV has no columns: {p}")

    return LoadedCsv(
        path=p,
        df=df,
        encoding=encoding,
        delimiter=delimiter,
        original_columns=list(df.columns),
    )
