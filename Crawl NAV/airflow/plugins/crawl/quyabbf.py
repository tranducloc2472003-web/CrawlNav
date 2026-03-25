import requests
import pandas as pd
from datetime import date, timedelta
from typing import Optional

# ================= CONFIG =================
WEBSITE = "abf.com.vn"
CURRENCY = "VND"
FUND_NAME = "ABBF"

BASE_API = "https://abf.com.vn/Ajax/Content/ChartStock"

HEADERS = {
    "accept": "*/*",
    "origin": "https://abf.com.vn",
    "referer": "https://abf.com.vn/quy-abbf/ket-qua-hoat-dong",
    "user-agent": "Mozilla/5.0",
    "x-requested-with": "XMLHttpRequest",
}
# ==========================================


# =====================================================
# 1️⃣ LÙI VỀ NGÀY LÀM VIỆC GẦN NHẤT (ABBF = T-1)
# =====================================================
def previous_business_day(d: date) -> date:
    d = d - timedelta(days=1)

    # CN → Thứ 6
    if d.weekday() == 6:
        d -= timedelta(days=2)

    # T7 → Thứ 6
    elif d.weekday() == 5:
        d -= timedelta(days=1)

    return d


# =====================================================
# 2️⃣ THỬ CÁC BIẾN THỂ FILENAME ABBF HAY SINH RA
# =====================================================
def resolve_abbf_file(nav_day: date) -> Optional[str]:
    base = nav_day.strftime("%d%m%y")

    suffixes = ["", "-copy1", "-copy2"]

    for suffix in suffixes:
        file_path = f"/Upload/abbf-{base}-data-nav-line-chart{suffix}.csv"
        url = f"{BASE_API}?str={file_path}"

        try:
            r = requests.post(url, headers=HEADERS, timeout=10)

            # ABBF nếu file tồn tại sẽ trả JSON list (không phải [])
            if r.status_code == 200 and r.text not in ("[]", ""):
                return file_path

        except Exception:
            continue

    return None


# =====================================================
# 3️⃣ MAIN CRAWLER
# =====================================================
def crawl_abbf_auto() -> pd.DataFrame:
    today = date.today()

    nav_day = previous_business_day(today)

    file_path = resolve_abbf_file(nav_day)

    if not file_path:
        print(f"⚠️ ABBF chưa upload NAV cho {nav_day}")
        return pd.DataFrame(columns=[
            "nav_date", "nav_value", "currency",
            "fund_name", "website", "import_date"
        ])

    url = f"{BASE_API}?str={file_path}"

    r = requests.post(url, headers=HEADERS, timeout=20)
    r.raise_for_status()

    data = r.json()

    if not data:
        return pd.DataFrame(columns=[
            "nav_date", "nav_value", "currency",
            "fund_name", "website", "import_date"
        ])

    df = pd.DataFrame(data, columns=["timestamp", "nav"])

    df["nav_date"] = pd.to_datetime(df["timestamp"], unit="ms").dt.date
    df["nav_value"] = pd.to_numeric(df["nav"], errors="coerce")

    df = df.dropna(subset=["nav_date", "nav_value"]).sort_values("nav_date")

    df["currency"] = CURRENCY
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
    ]].reset_index(drop=True)


# =====================================================
# 4️⃣ ENTRY POINT CHO AIRFLOW (GIỮ NGUYÊN INTERFACE)
# =====================================================
def crawl():
    return crawl_abbf_auto()


