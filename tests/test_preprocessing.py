import pandas as pd
import pytest

from src.preprocessing import build_documents, clean_dataframe


def test_cleaning_removes_empty_and_duplicates():
    df = pd.DataFrame({
        "Question": ["What courses?", "What courses?", "Hostel?", "  ", "Fees?"],
        "Answer": ["B.Tech", "B.Tech", "Yes", "Something", None],
    })
    clean, report = clean_dataframe(df)
    assert len(clean) == 2
    assert report["missing_removed"] == 2
    assert report["duplicates_removed"] == 1


def test_missing_columns_raise():
    with pytest.raises(ValueError):
        clean_dataframe(pd.DataFrame({"foo": [1]}))


def test_documents_keep_source_reference():
    clean, _ = clean_dataframe(pd.DataFrame({"question": ["Q1?", "Q2?"], "answer": ["A1", "A2"]}))
    docs = build_documents(clean)
    assert [d.id for d in docs] == [0, 1]
    assert "Question: Q1? Answer: A1" in docs[0].text


def test_bundled_dataset_is_clean():
    from src.config import DATA_PATH
    from src.data_loader import load_dataset
    clean, report = clean_dataframe(load_dataset(DATA_PATH))
    assert report["rows_final"] >= 30
    assert report["missing_removed"] == 0 and report["duplicates_removed"] == 0
