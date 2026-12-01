from pathlib import Path

from src.extraction.extract import extract_csv
from src.loading.raw_loader import load_raw_data
import logging

logger = logging.getLogger(__name__)

DATA_DIR = Path("data/raw")

def run_pipeline():
    datasets = {
        "orders": DATA_DIR / "orders.csv",
        "customers": DATA_DIR / "customers.csv",
        "products": DATA_DIR / "products.csv",
    }

    for table_name, file_path in datasets.items():
        df = extract_csv(str(file_path))

        load_raw_data(
            df=df,
            table_name=table_name,
            source_file=str(file_path),
        )

    logger.info("Raw ingestion pipeline completed successfully")

if __name__ == "__main__":
    run_pipeline()