import requests
import pandas as pd
import json
import urllib3
from datetime import date

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = "https://www.dragoncapital.com.vn/individual/vi/webruntime/api/apex/execute"

FUND_NAME = "DCBF"
WEBSITE = "dragoncapital.com.vn"


def crawl_dragon_dcbf() -> pd.DataFrame:
    today = date.today()
    today_str = today.strftime("%Y-%m-%d")

    cookies = {
        'CookieConsentPolicy': '0:1',
        'LSKey-c$CookieConsentPolicy': '0:1',
        '_ga': 'GA1.1.1638496187.1766395768',
        'LSKey-c$userPreferredLang': 'vi',
        'LSKey-c$forcedLandingVi': 'true',
    }

    headers = {
        'accept': '*/*',
        'accept-language': 'vi-VN,vi;q=0.9',
        'cache-control': 'no-cache',
        'pragma': 'no-cache',
        'referer': 'https://www.dragoncapital.com.vn/individual/vi/product/a0eJ2000001X9nBIAS/dcbf',
        'user-agent': 'Mozilla/5.0',
        'x-requested-with': 'XMLHttpRequest',
    }

    params = {
        'cacheable': 'true',
        'classname': '@udd/01pJ2000000CgSu',
        'isContinuation': 'false',
        'method': 'getHistoricalPricesDataByDateRangeV2',
        'namespace': '',
        'params': json.dumps({
            "benchmarkFundReportCode": "VN30TR Index",
            "chartDateFrom": "2013-06-09T17:00:00.000Z",
            "chartDateTo": f"{today_str}T16:59:59.999Z",
            "endDateIsoString": f"{today_str}T00:00:00.000Z",
            "fundCode": "VFB",
            "fundReportCode": "DCFB",
            "includingBenchmark": True,
            "siteId": "0DMJ2000000oLukOAE",
            "startDateIsoString": "2013-06-10T00:00:00.000Z"
        }),
        'language': 'vi',
        'asGuest': 'true',
        'htmlEncode': 'false',
    }

    r = requests.get(
        URL,
        params=params,
        headers=headers,
        cookies=cookies,
        timeout=20,
        verify=False,
    )
    r.raise_for_status()

    records = r.json().get("returnValue", {}).get("fundData", [])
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

    df["nav_date"] = pd.to_datetime(df["navDate"], errors="coerce").dt.date
    df["nav_value"] = pd.to_numeric(df["navPrice"], errors="coerce")
    df["currency"] = df["navCurrency"]

    df = (
        df.dropna(subset=["nav_date", "nav_value"])
          .sort_values("nav_date")
    )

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
    return crawl_dragon_dcbf()
