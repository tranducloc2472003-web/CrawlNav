import requests
import pandas as pd
from datetime import datetime, date

URL = "https://ssiam.com.vn/ssiam/hieu-qua-dau-tu-quy/compare-chart"

COOKIES = {
    '_ga': 'GA1.1.1389234187.1766474909',
    'Hash': '203155466.20480.0000',
    '_cfuvid': 'lwn4bAZ6X0FgjBXSVoJxEaDZgy130H.0gv_6QqlmksM-1767597263902-0.0.1.1-604800000',
}

HEADERS = {
    'accept': '*/*',
    'referer': 'https://ssiam.com.vn/thong-tin-chung-quy-vlgf',
    'user-agent': 'Mozilla/5.0',
    'x-requested-with': 'XMLHttpRequest',
}

FUND_NAME = "SSIAM_VLGF"
WEBSITE = "ssiam.com.vn"
CURRENCY = "VND"


def crawl_ssiam_vlgf() -> pd.DataFrame:
    today = date.today()

    params = {
        "page_id": "73",
        "page_compare_id": "vn_index",
        "date_started": "",
        "date_ended": today.strftime("%d/%m/%Y"),
    }

    try:
        r = requests.get(
            URL,
            params=params,
            cookies=COOKIES,
            headers=HEADERS,
            timeout=30
        )
        r.raise_for_status()

        raw_data = (
            r.json()
             .get("chartData", {})
             .get("data", [])
        )

        if not raw_data:
            return pd.DataFrame(columns=[
                "nav_date",
                "nav_value",
                "currency",
                "fund_name",
                "website",
                "import_date"
            ])

        rows = []
        for ts, nav in raw_data:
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
    df = crawl_ssiam_vlgf()
    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]
