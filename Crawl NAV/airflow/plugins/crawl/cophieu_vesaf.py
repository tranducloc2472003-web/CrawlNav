import cloudscraper
import pandas as pd
from io import StringIO
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date
import numpy as np
FUND_NAME = "VESAF"
URL = "https://vinacapital.com/wp-admin/admin-ajax.php"
WEBSITE = "vinacapital.com"


def crawl_vinacapital(funds, max_workers=5) -> pd.DataFrame:
    today = date.today()

    scraper = cloudscraper.create_scraper(
        browser={
            "browser": "chrome",
            "platform": "windows",
            "mobile": False
        }
    )

    def crawl_fund(fund_code):
        payload = {
            "action": "getloadchartstock",
            "fund": fund_code
        }

        resp = scraper.post(URL, data=payload, timeout=30)
        resp.raise_for_status()

        text = resp.text.strip()
        if not text:
            return None

        df = pd.read_csv(StringIO(text))
        df.columns = df.columns.str.lower()

        # ===== PARSE DATE =====
        df["nav_date"] = pd.to_datetime(
            df["date"], format="%Y%m%d", errors="coerce"
        ).dt.date

        # ===== PARSE NAV (lấy cột đầu tiên khác date) =====
        nav_cols = [c for c in df.columns if c not in ["date", "nav_date"]]
        if not nav_cols:
            return None

        nav_col = nav_cols[0]

        df["nav_value"] = (
            df[nav_col]
            .astype(str)
            .str.split(";")
            .str[0]
            .astype(float)
        )

        df["currency"] = "VND"
        df["website"] = WEBSITE
        df["import_date"] = today
        df["fund_name"] = FUND_NAME

        return df[[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ]]

    dfs = []

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(crawl_fund, fund): fund
            for fund in funds
        }

        for future in as_completed(futures):
            try:
                df = future.result()
                if df is not None and not df.empty:
                    dfs.append(df)
            except Exception as e:
                pass  # giữ im lặng đúng style m

    if not dfs:
        return pd.DataFrame(
            columns=["nav_date", "nav_value", "currency", "website", "import_date"]
        )

    final_df = pd.concat(dfs, ignore_index=True)

    # ===== KHÓA SCHEMA + DTYPE (ANTI FUTUREWARNING) =====
    final_df = final_df.astype({
        "nav_date": "object",
        "nav_value": "float64",
        "currency": "object",
        "fund_name": "object",
        "website": "object",
        "import_date": "object"
    })

    final_df = final_df.drop_duplicates(
        subset=["nav_date", "fund_name", "website"]
    )

    return final_df


# ===== AUTO GENERATED FOR AIRFLOW =====
def crawl():
    df = crawl_vinacapital(FUND_NAME)

    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]

