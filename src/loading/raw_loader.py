import logging
from datetime import datetime, timezone
from pathlib import Path
import uuid

import pandas as pd
from sqlalchemy import text
from src.database.connection import engine

logger = logging.getLogger(__name__)

def load_raw_data(
    df: pd.DataFrame,
    table_name: str,
    source_file: str
) -> int:
    """
    Load CSV data into the PostgreSQL raw schema.

    Replaces existing records from the same source file
    before inserting the latest data.
    """

    allowed_tables = {"orders", "customers", "products"}

    if table_name not in allowed_tables:
        raise ValueError(f"Invalid raw table: {table_name}")

    batch_id = str(uuid.uuid4())
    file_name = Path(source_file).name

    raw_df = df.copy()
    raw_df["batch_id"] = batch_id
    raw_df["source_file"] = file_name
    raw_df["ingested_at"] = datetime.now(timezone.utc)

    try:
        with engine.begin() as conn:
            conn.execute(
                text(f"""
                    DELETE FROM raw.{table_name}
                    WHERE source_file = :source_file
                """),
                {"source_file": file_name}
            )

            raw_df.to_sql(
                name=table_name,
                con=conn,
                schema="raw",
                if_exists="append",
                index=False,
                chunksize=1000,
                method="multi"
            )

        records_loaded = len(raw_df)

        logger.info(
            "Loaded %d records into raw.%s | Source: %s | Batch: %s",
            records_loaded,
            table_name,
            file_name,
            batch_id,
        )

        return records_loaded

    except Exception:
        logger.exception(
            "Failed to load source %s into raw.%s",
            file_name,
            table_name,
        )
        raise