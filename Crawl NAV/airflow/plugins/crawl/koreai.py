import requests
import pandas as pd
from datetime import date

URL = "https://koreainvestment.com.vn/api/chart/performance"

FUND_NAME = "KIM_GROWTH_VN30"
WEBSITE = "koreainvestment.com.vn"
CURRENCY = "VND"


def crawl_kim_growth_vn30() -> pd.DataFrame:
    today = date.today()

    cookies = {
        'cookieyes-consent': 'consentid:NjRpZUlZRkdsU0xrQ3R5RHBGSlNYRldVaWt1THl1MUo,consent:yes',
        '_gid': 'GA1.3.860559723.1767599445',
        '_ga': 'GA1.1.248702174.1766735455',
    }

    headers = {
        'accept': 'application/json, text/plain, */*',
        'accept-language': 'vi-VN,vi;q=0.9',
        'referer': 'https://koreainvestment.com.vn/vi/kim-fund/quy-etf-kim-growth-vn30',
        'user-agent': 'Mozilla/5.0',
    }

    params = {
        'template': 'FUEKIV30',
        'lang': 'vi',
        'fund_code': 'FUEKIV30',
    }

    r = requests.get(
        URL,
        params=params,
        cookies=cookies,
        headers=headers,
        timeout=20
    )
    r.raise_for_status()

    items = r.json().get("data", {}).get("items", [])
    if not items:
        return pd.DataFrame(columns=[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ])

    df = pd.DataFrame(items)

    df["nav_date"] = pd.to_datetime(df["date"], errors="coerce").dt.date
    df["nav_value"] = pd.to_numeric(df["nav_fund"], errors="coerce")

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
    return crawl_kim_growth_vn30()

