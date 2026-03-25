from sqlalchemy import create_engine, text

POSTGRES_URL = "postgresql+psycopg2://airflow:airflow@airflow-db:5432/airflow"


def upsert_nav_dataframe(df):
    engine = create_engine(POSTGRES_URL)

    insert_sql = """
    INSERT INTO nav_all (
        nav_date,
        nav_value,
        currency,
        fund_name,
        website,
        import_date
    )
    VALUES (
        :nav_date,
        :nav_value,
        :currency,
        :fund_name,
        :website,
        :import_date
    )
    ON CONFLICT (nav_date, fund_name)
    DO UPDATE SET
        nav_value = EXCLUDED.nav_value,
        currency = EXCLUDED.currency,
        website = EXCLUDED.website,
        import_date = EXCLUDED.import_date;
    """

    with engine.begin() as conn:
        conn.execute(
            text(insert_sql),
            df.to_dict(orient="records")
        )
def is_table_empty():
    engine = create_engine(POSTGRES_URL)
    with engine.begin() as conn:
        result = conn.execute(text("SELECT COUNT(*) FROM nav_all"))
        return result.scalar() == 0