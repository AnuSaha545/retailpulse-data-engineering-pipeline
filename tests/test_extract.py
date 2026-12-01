import pandas as pd
import pytest

from src.extraction.extract import extract_csv


def test_extract_csv_reads_file(tmp_path):
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text(
        "order_id,quantity\nO001,2\nO002,3\n",
        encoding="utf-8"
    )

    result = extract_csv(str(csv_file))

    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert list(result.columns) == ["order_id", "quantity"]


def test_extract_csv_file_not_found(tmp_path):
    missing_file = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        extract_csv(str(missing_file))