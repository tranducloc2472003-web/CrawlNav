import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime, date

URL = "https://www.pyn.fi/en/pyn-elite-fund/performance/"
WEBSITE = "pyn.fi"
FUND_NAME = "PYN_ELITE"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}


def crawl_pyn_elite() -> pd.DataFrame:
    try:
        r = requests.get(URL, headers=HEADERS, timeout=20)
        r.raise_for_status()

        soup = BeautifulSoup(r.text, "html.parser")

        nav_text = soup.find(
            string=lambda t: t and "PYN Elite NAV" in t
        )

        if not nav_text:
            return pd.DataFrame(columns=[
                "nav_date",
                "nav_value",
                "currency",
                "fund_name",
                "website",
                "import_date"
            ])

        # Ví dụ:
        # "PYN Elite NAV 22.12.2025 567.295 €"
        parts = nav_text.strip().split()

        nav_date = datetime.strptime(
            parts[3], "%d.%m.%Y"
        ).date()

        nav_value = float(parts[4].replace(",", ""))

        return pd.DataFrame([{
            "nav_date": nav_date,
            "nav_value": nav_value,
            "currency": "EUR",
            "fund_name": FUND_NAME,
            "website": WEBSITE,
            "import_date": date.today()
        }])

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
    df = crawl_pyn_elite()

    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]
