import requests
from bs4 import BeautifulSoup
import json
import pandas as pd
from datetime import date

FUND_NAME = "K_VIETNAM"
WEBSITE = "kasikornasset.com"
CURRENCY = "THB"

URL = "https://www.kasikornasset.com/kasset/en/mutual-fund/fund-template/Pages/k-vietnam.aspx"


def crawl_k_vietnam() -> pd.DataFrame:
    try:
        resp = requests.get(URL, timeout=30)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        div = soup.find("div", id="DataPerNavTable_DIV")

        if div is None:
            return pd.DataFrame(columns=[
                "nav_date",
                "nav_value",
                "currency",
                "fund_name",
                "website",
                "import_date"
            ])

        data = json.loads(div.text.strip())
        df = pd.DataFrame(data)

        # bỏ .NET date nếu có
        if "date" in df.columns:
            df = df.drop(columns=["date"])

        # Phật lịch → Dương lịch
        df[["day", "month", "year_be"]] = df["dateFormat"].str.split("/", expand=True)
        df["year"] = df["year_be"].astype(int) - 543

        df["nav_date"] = pd.to_datetime(
            df["year"].astype(str)
            + "-"
            + df["month"].astype(str).str.zfill(2)
            + "-"
            + df["day"].astype(str).str.zfill(2),
            errors="coerce"
        ).dt.date

        df["nav_value"] = pd.to_numeric(df["nav"], errors="coerce")

        df = (
            df.dropna(subset=["nav_date", "nav_value"])
              .sort_values("nav_date")
              .reset_index(drop=True)
        )

        if df.empty:
            return pd.DataFrame(columns=[
                "nav_date",
                "nav_value",
                "currency",
                "fund_name",
                "website",
                "import_date"
            ])

        df["currency"] = CURRENCY
        df["fund_name"] = FUND_NAME
        df["website"] = WEBSITE
        df["import_date"] = date.today()

        return df[[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ]]

    except Exception:
        return pd.DataFrame(columns=[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ])


# ===== AUTO GENERATED FOR AIRFLOW =====
def crawl():
    df = crawl_k_vietnam()

    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]
