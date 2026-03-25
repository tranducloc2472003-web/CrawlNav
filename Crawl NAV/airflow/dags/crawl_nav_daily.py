from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, date, timedelta
import logging
import pendulum
from db.postgres_writer import upsert_nav_dataframe
from crawl.run_all import crawl_all_funds
local_tz = pendulum.timezone("Asia/Ho_Chi_Minh")
logger = logging.getLogger("airflow.task")

def run_daily():
    df = crawl_all_funds()

    yesterday = date.today() - timedelta(days=1)
    df = df[df["nav_date"] == yesterday]
    df["import_date"] = date.today()

    if df.empty:
        logger.warning("⚠️ NO NAV FOR YESTERDAY")
        return

    logger.info(f"🔥 DAILY LOAD: {len(df)} rows")

    logger.info("\n" + df.groupby("fund_name").size().to_string())

    upsert_nav_dataframe(df)

with DAG(
    dag_id="crawl_nav_daily",
    start_date=datetime(2026, 1, 16, tzinfo=local_tz),
    schedule_interval="0 9 * * *",  # 7h sáng
    catchup=False,
    tags=["nav", "daily"],
) as dag:

    PythonOperator(
        task_id="load_daily",
        python_callable=run_daily
    )
