import requests
import pandas as pd
from datetime import date

COOKIES = {
    "wt_cookiecontrol": "1",
    "CONSENTMGR": "consent:true",
}

HEADERS = {
    "accept": "application/json",
    "client-id": "passive-frontend",
    "content-type": "application/json",
    "referer": "https://etf.dws.com/en-lu/LU0322252924-vietnam-swap-ucits-etf-1c/",
    "user-agent": "Mozilla/5.0",
}

URL = "https://etf.dws.com/api/pdp/en-lu/etf/LU0322252924-vietnam-swap-ucits-etf-1c/performancechart"

FUND_NAME = "DWS_VIETNAM_ETF"
WEBSITE = "etf.dws.com"
CURRENCY = "USD"


def crawl_dws_vietnam_etf() -> pd.DataFrame:
    today = date.today()

    try:
        r = requests.get(
            URL,
            headers=HEADERS,
            cookies=COOKIES,
            timeout=30
        )
        r.raise_for_status()

        data = r.json()

        # ===== FIX QUAN TRỌNG: LẤY ĐÚNG VALUES =====
        values = (
            data.get("values")
            or data.get("performanceChart", {}).get("values")
            or data.get("data", {}).get("values")
            or []
        )

        if not values:
            return pd.DataFrame(columns=[
                "nav_date",
                "nav_value",
                "currency",
                "fund_name",
                "website",
                "import_date"
            ])

        rows = []

        for item in values:
            ts = item[0]
            nav = item[1][0][0]   # ETF NAV

            if nav is None:
                continue

            rows.append({
                "nav_date": pd.to_datetime(ts, unit="ms").date(),
                "nav_value": float(nav),
                "currency": CURRENCY,
                "fund_name": FUND_NAME,
                "website": WEBSITE,
                "import_date": today
            })

        if not rows:
            return pd.DataFrame(columns=[
                "nav_date",
                "nav_value",
                "currency",
                "fund_name",
                "website",
                "import_date"
            ])

        return (
            pd.DataFrame(rows)
              .sort_values("nav_date")
              .reset_index(drop=True)
        )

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
    df = crawl_dws_vietnam_etf()
    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]


