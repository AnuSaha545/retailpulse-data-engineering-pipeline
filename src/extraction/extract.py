import logging
from pathlib import Path

import pandas as pd
logger = logging.getLogger(__name__)

def extract_csv(file_path: str) -> pd.DataFrame:
    """
    Extract data from a CSV file into a Pandas DataFrame.
    """

    path = Path(file_path)

    if not path.exists():
        logger.error("Source file not found: %s", path)
        raise FileNotFoundError(f"File not found: {path}")

    try:
        df = pd.read_csv(path, dtype=str)

        logger.info(
            "Extracted %d records from %s",
            len(df),
            path.name,
        )

        return df

    except Exception:
        logger.exception("Failed to extract data from %s", path.name)
        raise