import cloudscraper
import pandas as pd
from io import StringIO
from datetime import date
import numpy as np

URL = "https://vinacapital.com/wp-admin/admin-ajax.php"
WEBSITE = "vinacapital.com"
CURRENCY = "VND"
FUND_NAME = "VIBF"


def crawl_vinacapital_vibf() -> pd.DataFrame:
    today = date.today()

    scraper = cloudscraper.create_scraper(
        browser={
            "browser": "chrome",
            "platform": "windows",
            "mobile": False
        }
    )

    payload = {
        "action": "getloadchartstock",
        "fundname": FUND_NAME
    }

    resp = scraper.post(URL, data=payload, timeout=30)
    resp.raise_for_status()

    text = resp.text.strip()
    if not text:
        return pd.DataFrame(
            columns=["nav_date", "nav_value", "currency", "website", "import_date"]
        )

    df = pd.read_csv(StringIO(text))
    df.columns = df.columns.str.lower()

    # ===== PARSE DATE =====
    df["nav_date"] = pd.to_datetime(
        df["date"], format="%Y%m%d", errors="coerce"
    ).dt.date

    # ===== LẤY CỘT NAV (cột đầu tiên khác date) =====
    nav_cols = [c for c in df.columns if c not in ["date", "nav_date"]]
    if not nav_cols:
        return pd.DataFrame(
            columns=["nav_date", "nav_value", "currency", "website", "import_date"]
        )

    nav_col = nav_cols[0]

    df["nav_value"] = (
        df[nav_col]
        .astype(str)
        .str.split(";").str[0]
        .replace("", np.nan)
        .astype(float)
    )

    df["currency"] = CURRENCY
    df["website"] = WEBSITE
    df["import_date"] = today
    df["fund_name"] = FUND_NAME

    df = df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]

    # ===== KHÓA SCHEMA + DTYPE (ANTI FUTUREWARNING) =====
    df = df.astype({
        "nav_date": "object",
        "nav_value": "float64",
        "currency": "object",
        "fund_name": "object",
        "website": "object",
        "import_date": "object"
    })

    return (
        df.dropna(subset=["nav_date", "nav_value"])
          .sort_values("nav_date")
          .reset_index(drop=True)
    )




# ===== AUTO GENERATED FOR AIRFLOW =====
def crawl():
    df = crawl_vinacapital_vibf()

    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]

