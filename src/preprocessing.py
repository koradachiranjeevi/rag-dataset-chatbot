"""Steps 1-2: clean the dataset and convert every record into a searchable document."""
from dataclasses import dataclass
from typing import Dict, List, Tuple

import pandas as pd

REQUIRED_COLUMNS = {"question", "answer"}


@dataclass
class Document:
    id: int            # row reference, kept so sources can be shown in the UI
    category: str
    question: str
    answer: str
    text: str          # the text that gets embedded and sent to the LLM as context


def clean_dataframe(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Normalise columns, drop empty and duplicate records. Returns (clean_df, report)."""
    df = df.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Dataset must contain columns {sorted(REQUIRED_COLUMNS)}; missing {sorted(missing)}")
    if "category" not in df.columns:
        df["category"] = "General"

    report = {"rows_loaded": len(df)}
    for col in ("question", "answer", "category"):
        df[col] = df[col].astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
        df[col] = df[col].replace("", pd.NA)
    df["category"] = df["category"].fillna("General")

    before = len(df)
    df = df.dropna(subset=["question", "answer"])
    report["missing_removed"] = before - len(df)

    before = len(df)
    key = df["question"].str.lower() + "||" + df["answer"].str.lower()
    df = df[~key.duplicated(keep="first")]
    df = df[~df["question"].str.lower().duplicated(keep="first")]
    report["duplicates_removed"] = before - len(df)

    df = df.reset_index(drop=True)
    report["rows_final"] = len(df)
    return df[["category", "question", "answer"]], report


def build_documents(df: pd.DataFrame) -> List[Document]:
    """One FAQ record = one document (records are short, so no further chunking is needed)."""
    docs = []
    for i, row in df.iterrows():
        text = f"Category: {row['category']}. Question: {row['question']} Answer: {row['answer']}"
        docs.append(Document(int(i), str(row["category"]), str(row["question"]), str(row["answer"]), text))
    return docs
