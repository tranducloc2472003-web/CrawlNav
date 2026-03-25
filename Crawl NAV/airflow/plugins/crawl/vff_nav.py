import cloudscraper
import pandas as pd
from io import StringIO
from datetime import date
import numpy as np

URL = "https://vinacapital.com/wp-admin/admin-ajax.php"

WEBSITE = "vinacapital.com"
CURRENCY = "VND"
FUND_NAME = "VFF"


def crawl_vinacapital_vff() -> pd.DataFrame:
    today = date.today()

    scraper = cloudscraper.create_scraper(
        browser={"browser": "chrome", "platform": "windows", "mobile": False}
    )

    payload = {
        "action": "getloadchartstock",
        "fundname": FUND_NAME
    }

    resp = scraper.post(URL, data=payload, timeout=30)
    resp.raise_for_status()

    text = resp.text.strip()
    if not text:
        return pd.DataFrame(columns=[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ])

    # ===== DETECT HEADER =====
    first_line = text.splitlines()[0]
    has_header = not first_line.split(",")[0].isdigit()

    df = pd.read_csv(
        StringIO(text),
        header=0 if has_header else None
    )

    if not has_header:
        df.columns = ["date"] + [f"col{i}" for i in range(1, len(df.columns))]

    df.columns = df.columns.str.lower()

    if "date" not in df.columns:
        return pd.DataFrame(columns=[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ])

    # ===== LẤY CỘT NAV =====
    nav_col = [c for c in df.columns if c != "date"][0]

    df["nav_value"] = (
        df[nav_col]
        .astype(str)
        .str.split(";").str[0]
        .str.replace(",", "", regex=False)
        .replace("", np.nan)
        .astype(float)
    )

    df["nav_date"] = pd.to_datetime(
        df["date"], format="%Y%m%d", errors="coerce"
    ).dt.date

    df = df.dropna(subset=["nav_date", "nav_value"]).sort_values("nav_date")

    df["currency"] = CURRENCY
    df["fund_name"] = FUND_NAME
    df["website"] = WEBSITE
    df["import_date"] = today

    return (
        df[[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ]]
        .reset_index(drop=True)
    )


# ===== AUTO GENERATED FOR AIRFLOW =====
def crawl():
    return crawl_vinacapital_vff()
