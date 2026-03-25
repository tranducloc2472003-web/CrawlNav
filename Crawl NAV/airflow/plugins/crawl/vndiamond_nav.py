import requests
import pandas as pd
from datetime import date
import json
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = "https://www.dragoncapital.com.vn/individual/vi/webruntime/api/apex/execute"

FUND_NAME = "VNDIAMOND"
WEBSITE = "dragoncapital.com.vn"

FUND_CONFIG = {
    "fund_code": "VFMVND",
    "fund_report_code": "DCVFMVN DIAMOND",
    "benchmark_code": "VND Index",
    "start_date": "2020-04-22",
}


def crawl_dragoncapital_vndiamond() -> pd.DataFrame:
    today = date.today()
    today_str = today.strftime("%Y-%m-%d")

    params = {
        "cacheable": "true",
        "classname": "@udd/01pJ2000000CgSu",
        "isContinuation": "false",
        "method": "getHistoricalPricesDataByDateRangeV2",
        "namespace": "",
        "params": json.dumps({
            "benchmarkFundReportCode": FUND_CONFIG["benchmark_code"],
            "chartDateFrom": f"{FUND_CONFIG['start_date']}T17:00:00.000Z",
            "chartDateTo": f"{today_str}T16:59:59.999Z",
            "endDateIsoString": f"{today_str}T00:00:00.000Z",
            "fundCode": FUND_CONFIG["fund_code"],
            "fundReportCode": FUND_CONFIG["fund_report_code"],
            "includingBenchmark": True,
            "siteId": "0DMJ2000000oLukOAE",
            "startDateIsoString": f"{FUND_CONFIG['start_date']}T00:00:00.000Z"
        }),
        "language": "vi",
        "asGuest": "true",
        "htmlEncode": "false",
    }

    try:
        r = requests.get(
            URL,
            params=params,
            timeout=30,
            verify=False
        )
        r.raise_for_status()

        records = (
            r.json()
             .get("returnValue", {})
             .get("fundData", [])
        )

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

        df["navDate"] = pd.to_datetime(df["navDate"], errors="coerce")
        df = df.dropna(subset=["navDate", "navPrice"])

        df = df.rename(columns={
            "navDate": "nav_date",
            "navPrice": "nav_value",
            "navCurrency": "currency"
        })

        df["nav_date"] = df["nav_date"].dt.date
        df["fund_name"] = FUND_NAME
        df["website"] = WEBSITE
        df["import_date"] = today

        return df[[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ]].sort_values("nav_date").reset_index(drop=True)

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
    df = crawl_dragoncapital_vndiamond()

    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]