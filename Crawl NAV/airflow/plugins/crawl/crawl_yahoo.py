import requests
import pandas as pd
from datetime import date
import time

SYMBOL = "00885.TW"
FUND_NAME = "YAHOO_00885"
WEBSITE = "finance.yahoo.com"


def crawl_yahoo() -> pd.DataFrame:
    headers = {
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "accept": "*/*",
        "referer": "https://finance.yahoo.com/",
    }

    try:
        params = {
            "events": "capitalGain|div|split",
            "formatted": "true",
            "includeAdjustedClose": "true",
            "interval": "1d",
            "period1": "1617066000",
            "period2": str(int(time.time())),
            "symbol": SYMBOL,
            "lang": "en-US",
            "region": "US",
        }

        r = requests.get(
            f"https://query1.finance.yahoo.com/v8/finance/chart/{SYMBOL}",
            params=params,
            headers=headers,
            timeout=30
        )
        r.raise_for_status()

        data = r.json().get("chart", {}).get("result")

        if not data:
            return pd.DataFrame(columns=[
                "nav_date",
                "nav_value",
                "currency",
                "fund_name",
                "website",
                "import_date"
            ])

        result = data[0]
        timestamps = result.get("timestamp", [])
        adjcloses = (
            result.get("indicators", {})
                  .get("adjclose", [{}])[0]
                  .get("adjclose", [])
        )
        currency = result.get("meta", {}).get("currency")

        rows = []
        for ts, nav in zip(timestamps, adjcloses):
            if nav is None:
                continue

            rows.append({
                "nav_date": pd.to_datetime(ts, unit="s").date(),
                "nav_value": round(float(nav), 6),
                "currency": currency,
                "fund_name": FUND_NAME,
                "website": WEBSITE,
                "import_date": date.today()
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

        return pd.DataFrame(rows)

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
    df = crawl_yahoo()

    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]
