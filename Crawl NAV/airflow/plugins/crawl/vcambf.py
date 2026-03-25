import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
import html
from datetime import date

WEBSITE = "vietcapital.com.vn"
CURRENCY = "VND"
FUND_NAME = "VCAMBF"


def crawl_vcambf() -> pd.DataFrame:
    today = date.today()

    url = "https://vietcapital.com.vn/funds/vcambf"
    headers = {"User-Agent": "Mozilla/5.0"}

    r = requests.get(url, headers=headers, timeout=30)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")

    canvas = soup.find("canvas", attrs={"data-chart-dataset-1": True})
    if not canvas:
        return pd.DataFrame(columns=[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ])

    nav = json.loads(canvas["data-chart-dataset-1"])

    labels_raw = html.unescape(canvas["data-chart-labels"])
    dates = json.loads(labels_raw)

    if len(dates) != len(nav):
        return pd.DataFrame(columns=[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ])

    df = pd.DataFrame({
        "nav_date": pd.to_datetime(
            dates, format="%d-%m-%Y", errors="coerce"
        ).date,
        "nav_value": pd.to_numeric(nav, errors="coerce")
    })

    df = (
        df.dropna(subset=["nav_date", "nav_value"])
          .sort_values("nav_date")
    )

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
    return crawl_vcambf()
