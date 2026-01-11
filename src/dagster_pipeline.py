from dagster import job, op, get_dagster_logger
from src.ingest_static import ingest_static_data

@op
def static_ingestion_op():
    logger = get_dagster_logger()
    result = ingest_static_data()
    logger.info(result)

@job
def static_ingestion_job():
    static_ingestion_op()
