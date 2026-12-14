"""Step 1: read a CSV / JSON file into a raw DataFrame."""
from pathlib import Path
from typing import BinaryIO, Union

import pandas as pd


def load_dataset(source: Union[str, Path, BinaryIO], filename: str = "") -> pd.DataFrame:
    """Load a CSV or JSON dataset from a path or an uploaded file object."""
    name = (filename or str(getattr(source, "name", source))).lower()
    try:
        if name.endswith(".json"):
            return pd.read_json(source)
        if name.endswith(".csv"):
            return pd.read_csv(source)
    except Exception as exc:  # unreadable / malformed file
        raise ValueError(f"Could not read dataset '{name}': {exc}") from exc
    raise ValueError("Unsupported file type. Please provide a .csv or .json file.")
