import requests
import json
import pandas as pd
from datetime import date

URL = "https://www.eastspring.com/vn/funds/enf/funddetails/GetVN_NAVData"

FUND_NAME = "V00ENF"
WEBSITE = "eastspring.com"
CURRENCY = "VND"


def crawl_eastspring_v00enf() -> pd.DataFrame:
    today = date.today()

    cookies = {
        'visid_incap_2331812': '8bHavMB8RtuA39eMZOzA+/tDTmkAAAAAQUIPAAAAAABaYUNsjeF+oHjE4K5trTro',
        'ASP.NET_SessionId': 'gxifyixvuxeuqdtklwzqddl0',
        '__RequestVerificationToken': 'q-Lfx7GZr-9AzNyeQoA6HbSN5PUtfyHiiaBs0hB3hq3ZqgWwksWW6oFlaQo6EepxhljxP0QSoEbShTmZNlq8XENZ8XJiPsjV64VXBQeXup01',
    }

    headers = {
        'accept': 'application/json, text/javascript, */*; q=0.01',
        'content-type': 'application/x-www-form-urlencoded; charset=UTF-8',
        'origin': 'https://www.eastspring.com',
        'referer': 'https://www.eastspring.com/vn/funds/enf/funddetails?fundcode=V00ENF',
        'user-agent': 'Mozilla/5.0',
        'x-requested-with': 'XMLHttpRequest',
    }

    payload = {
        '__RequestVerificationToken': '8jWSEtMXPXjk0xk9s1v5HR9evCraKv79zy_fMH427daUn1I79NPrifLM74KIXf5HevJJjJyGSYdjgKNHsQE83cbH8LmEzpCA8q_-3Bla00A1',
        'isincode': 'V00ENF',
        'period': 'All',
        'fromdate': '',
        'todate': '',
        'langName': 'vi',
    }

    r = requests.post(
        URL,
        cookies=cookies,
        headers=headers,
        data=payload,
        timeout=30,
    )
    r.raise_for_status()

    # ⚠️ API trả JSON string bọc ngoài
    raw = r.json()
    records = json.loads(raw)

    if not records:
        return pd.DataFrame(columns=[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ])

    df = pd.DataFrame(records)

    df["nav_date"] = pd.to_datetime(
        df["datetime"], unit="ms", errors="coerce"
    ).dt.date

    df["nav_value"] = pd.to_numeric(df["Price"], errors="coerce")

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
    return crawl_eastspring_v00enf()
