from datetime import date

def insert_df(df, engine):
    if df is None or df.empty:
        return

    df["import_date"] = date.today()

    df = df[[
        "nav_date",
        "nav_value",
        "currency",
        "website",
        "import_date"
    ]]

    df.to_sql(
        "nav_all",
        con=engine,
        if_exists="append",
        index=False
    )
