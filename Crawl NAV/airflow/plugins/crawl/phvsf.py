import requests
import pandas as pd
import time
from datetime import date

WEBSITE = "phfm.vn"
CURRENCY = "VND"
FUND_NAME = "PHVSF"


def crawl_phvsf() -> pd.DataFrame:
    today = date.today()
    current_timestamp = int(time.time() * 1000)

    cookies = {
        'qtrans_front_language': 'vi',
        '_ga': 'GA1.1.1426404395.1767670196',
        '_ga_PPZB5YMJPL': 'GS2.1.s1767670196$o1$g1$t1767670791$j59$l0$h0',
    }

    headers = {
        'Accept': '*/*',
        'Accept-Language': 'vi-VN,vi;q=0.9',
        'Cache-Control': 'no-cache',
        'Connection': 'keep-alive',
        'Referer': 'https://www.phfm.vn/vi/product-service/performance/',
        'User-Agent': 'Mozilla/5.0',
        'X-Requested-With': 'XMLHttpRequest',
    }

    params = {
        'fund_name': FUND_NAME,
        'fund_compare_name': 'VNINDEX',
        'date_started': '1673110799999',
        'date_ended': str(current_timestamp),
        'action': 'chartdata',
    }

    r = requests.get(
        'https://www.phfm.vn/wp-admin/admin-ajax.php',
        params=params,
        cookies=cookies,
        headers=headers,
        timeout=30
    )
    r.raise_for_status()

    raw_list = r.json().get("chartData", {}).get("data", [])
    if not raw_list:
        return pd.DataFrame(columns=[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ])

    df = pd.DataFrame(raw_list, columns=["timestamp", "nav"])

    df["nav_date"] = pd.to_datetime(
        df["timestamp"], unit="ms", errors="coerce"
    ).dt.date

    df["nav_value"] = (
        pd.to_numeric(df["nav"], errors="coerce")
          .round(3)
    )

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
    return crawl_phvsf()
