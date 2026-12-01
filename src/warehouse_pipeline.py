import logging

from src.transformation.stage_data import build_staging
from src.loading.warehouse_loader import load_warehouse

logger = logging.getLogger(__name__)

def run_warehouse_pipeline():
    logger.info("Starting staging process")
    build_staging()

    logger.info("Starting warehouse loading")
    load_warehouse()

    logger.info("Warehouse pipeline completed successfully")

if __name__ == "__main__":
    run_warehouse_pipeline()