import requests
import pandas as pd
from datetime import date
import json

FUND_NAME = "VANECK_VNM"
WEBSITE = "vaneck.com"


def crawl_vaneck_vnm() -> pd.DataFrame:
    today = date.today().strftime("%Y-%m-%d")

    cookies = {
        "ve-country-us": "iso%3Dus%26investortype%3Dretail%26language%3Den%26disclaimer%3Dtrue",
        "sitelanguage": "en",
    }

    headers = {
        "accept": "*/*",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "origin": "https://www.vaneck.com",
        "referer": "https://www.vaneck.com/us/en/chart.aspx?tkr=VNM",
        "user-agent": "Mozilla/5.0",
        "x-requested-with": "XMLHttpRequest",
    }

    data = {
        "filterJson": json.dumps({
            "Ticker": "VNM",
            "StartTime": "08/11/2009",
            "EndTime": today,
            "ChartType": "price"
        })
    }

    try:
        r = requests.post(
            "https://www.vaneck.com/Main/FundListingUs/GetChartData",
            cookies=cookies,
            headers=headers,
            data=data,
            timeout=30
        )
        r.raise_for_status()

        raw = r.json()
        chart_data = raw.get("Result", [{}])[0].get("ChartData", [])

        if not chart_data:
            return pd.DataFrame(columns=[
                "nav_date",
                "nav_value",
                "currency",
                "fund_name",
                "website",
                "import_date"
            ])

        rows = []

        for item in chart_data:
            year, month, day, nav = item.split(",")

            nav_date = pd.Timestamp(
                year=int(year),
                month=int(month) + 1,  # JS month
                day=int(day)
            ).date()

            rows.append({
                "nav_date": nav_date,
                "nav_value": round(float(nav), 4),
                "currency": "USD",
                "fund_name": FUND_NAME,
                "website": WEBSITE,
                "import_date": date.today()
            })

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
    df = crawl_vaneck_vnm()

    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]
