import pandas as pd
import requests
import json
from datetime import date

URL = "https://www.eastspring.com/vn/funds/enf/funddetails/GetVN_NAVData"

FUND_NAME = "EVESG"
WEBSITE = "eastspring.com"
CURRENCY = "VND"


def crawl_eastspring_evesg() -> pd.DataFrame:
    today = date.today()

    cookies = {
        "visid_incap_2331812": "8bHavMB8RtuA39eMZOzA+/tDTmkAAAAAQUIPAAAAAABaYUNsjeF+oHjE4K5trTro",
        "ASP.NET_SessionId": "2lnp2n2ufplghqztoxo4hbrq",
        "__RequestVerificationToken": "tL7MGxn1SOJyZ8-XS85RcQrvVYC1xPk9SAzuH4QAvPhx7F2KHaVT7HOUGHHTxe7c_fq_KRj8IRQ6zX444nrKFe8LrBuQjhrXt_qzo5dzdkA1",
    }

    headers = {
        "accept": "application/json, text/javascript, */*; q=0.01",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "origin": "https://www.eastspring.com",
        "referer": "https://www.eastspring.com/vn/funds/enf/funddetails?fundcode=EVESG",
        "user-agent": "Mozilla/5.0",
        "x-requested-with": "XMLHttpRequest",
    }

    payload = {
        "__RequestVerificationToken": "OI8e-m4tIR1vxpqV7WGSROdvRHoRhLZyz89xBdGfxAb9js2RAIOvAR-9cnbgUWi9JXRcP9tz8SGTC3jBnjD1R9RljsrxfLlf8pc_35YoV3s1",
        "isincode": FUND_NAME,
        "period": "All",
        "fromdate": "",
        "todate": "",
        "langName": "vi",
    }

    resp = requests.post(
        URL,
        cookies=cookies,
        headers=headers,
        data=payload,
        timeout=30,
    )
    resp.raise_for_status()

    # API trả JSON dạng string
    if not resp.text.strip().startswith('"'):
        return pd.DataFrame(columns=[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ])

    raw = resp.json()
    data = json.loads(raw)

    df = pd.DataFrame(data)
    if df.empty:
        return pd.DataFrame(columns=[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ])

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
    return crawl_eastspring_evesg()


