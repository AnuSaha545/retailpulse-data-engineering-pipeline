import logging

from src.logging_config import setup_logging
from src.pipeline import run_pipeline as run_raw_pipeline
from src.warehouse_pipeline import run_warehouse_pipeline
from src.validation.pipeline_checks import validate_pipeline

def run_full_pipeline():
    setup_logging()
    logger = logging.getLogger("retailpulse")
    logger.info("Starting RetailPulse full pipeline")

    try:
        logger.info("Step 1: Raw ingestion")
        run_raw_pipeline()

        logger.info("Step 2: Staging and warehouse")
        run_warehouse_pipeline()

        logger.info("Step 3: Pipeline validation")
        validate_pipeline()

        logger.info("RetailPulse full pipeline completed successfully")

    except Exception:
        logger.exception("RetailPulse pipeline failed")
        raise

if __name__ == "__main__":
    run_full_pipeline()