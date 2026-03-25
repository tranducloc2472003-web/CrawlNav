import requests
import pandas as pd
from datetime import date

URL = "https://www.vietnamholding.com/umbraco/surface/ChartsJsonProvider/GetPerformanceChartData"

FUND_NAME = "VIETNAM_HOLDING"
WEBSITE = "vietnamholding.com"


def crawl_vietnam_holding(currency="GBP") -> pd.DataFrame:
    today = date.today()

    cookies = {
        "_ga": "GA1.1.607829973.1766476816",
        "_gid": "GA1.2.1323430433.1767598914",
    }

    headers = {
        "accept": "application/json, text/javascript, */*; q=0.01",
        "referer": "https://www.vietnamholding.com/investors/performance/",
        "user-agent": "Mozilla/5.0",
        "x-requested-with": "XMLHttpRequest",
    }

    params = {
        "currency": currency.lower(),
        "startDate": "",
    }

    try:
        r = requests.get(
            URL,
            params=params,
            cookies=cookies,
            headers=headers,
            timeout=30,
        )
        r.raise_for_status()

        data = r.json()

        dates = data.get("Dates", [])
        values = data.get("VnhNavValues", [])

        rows = []
        for d, nav in zip(dates, values):
            if nav is None:
                continue

            rows.append({
                "nav_date": pd.to_datetime(d).date(),
                "nav_value": float(nav),
                "currency": currency.upper(),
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
    df = crawl_vietnam_holding()
    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]

