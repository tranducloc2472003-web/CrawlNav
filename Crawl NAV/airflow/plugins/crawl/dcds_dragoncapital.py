import requests
import pandas as pd
import json
import urllib3
from datetime import date

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

URL = "https://www.dragoncapital.com.vn/individual/vi/webruntime/api/apex/execute"

FUND_NAME = "DRAGON_DCDS"
WEBSITE = "dragoncapital.com.vn"


def crawl_dragon_dcds() -> pd.DataFrame:
    today = date.today()
    today_str = today.strftime("%Y-%m-%d")

    cookies = {
        "CookieConsentPolicy": "0:1",
        "LSKey-c$CookieConsentPolicy": "0:1",
        "_ga": "GA1.1.1638496187.1766395768",
        "LSKey-c$userPreferredLang": "vi",
        "LSKey-c$forcedLandingVi": "true",
    }

    headers = {
        "accept": "*/*",
        "referer": "https://www.dragoncapital.com.vn/",
        "user-agent": "Mozilla/5.0",
        "x-requested-with": "XMLHttpRequest",
    }

    params = {
        "cacheable": "true",
        "classname": "@udd/01pJ2000000CgSu",
        "isContinuation": "false",
        "method": "getHistoricalPricesDataByDateRangeV2",
        "namespace": "",
        "params": json.dumps({
            "benchmarkFundReportCode": "VNINDEX Index",
            "chartDateFrom": "2004-05-19T17:00:00.000Z",
            "chartDateTo": f"{today_str}T16:59:59.999Z",
            "endDateIsoString": f"{today_str}T00:00:00.000Z",
            "fundCode": "VF1",
            "fundReportCode": "DCDS",
            "includingBenchmark": True,
            "siteId": "0DMJ2000000oLukOAE",
            "startDateIsoString": "2004-05-20T00:00:00.000Z"
        }),
        "language": "vi",
        "asGuest": "true",
        "htmlEncode": "false",
    }

    try:
        r = requests.get(
            URL,
            params=params,
            cookies=cookies,
            headers=headers,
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

        rows = []
        for rec in records:
            if rec.get("navPrice") is None:
                continue

            rows.append({
                "nav_date": pd.to_datetime(rec["navDate"]).date(),
                "nav_value": float(rec["navPrice"]),
                "currency": rec.get("navCurrency"),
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
    df = crawl_dragon_dcds()
    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]