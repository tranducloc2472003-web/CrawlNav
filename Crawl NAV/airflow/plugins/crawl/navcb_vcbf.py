import pandas as pd
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from datetime import date
from crawl.utils.selenium_driver import create_chrome_driver
import time

URL = "https://www.vcbf.com/quy-mo/cac-quy-mo/quy-dau-tu-can-bang-chien-luoc-vcbf/#?tabid=102"

WEBSITE = "vcbf.com"
CURRENCY = "VND"
FUND_NAME = "VCBF_NAVMARK"


def crawl_vcbf_navmark() -> pd.DataFrame:
    today = date.today()

    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--window-size=1920,1080")

    driver = create_chrome_driver()


    try:
        driver.get(URL)

        # ⏳ đợi Highcharts load
        WebDriverWait(driver, 30).until(
            lambda d: d.execute_script(
                "return window.Highcharts && Highcharts.charts.length > 0"
            )
        )

        time.sleep(3)

        data = driver.execute_script("""
            let rows = [];

            Highcharts.charts.forEach(chart => {
                if (!chart || !chart.series) return;

                chart.series.forEach(s => {
                    const name = (s.name || "").toLowerCase();

                    if (
                        name.includes("benchmark") ||
                        name.includes("mark") ||
                        name.includes("tham chiếu")
                    ) {
                        s.points.forEach(p => {
                            if (p.x && p.y !== null) {
                                rows.push({
                                    nav_date: new Date(p.x).toISOString().slice(0,10),
                                    nav_value: p.y
                                });
                            }
                        });
                    }
                });
            });

            return rows;
        """)

    finally:
        driver.quit()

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

    df["nav_date"] = pd.to_datetime(df["nav_date"], errors="coerce").dt.date
    df["nav_value"] = pd.to_numeric(df["nav_value"], errors="coerce").round(2)

    df = (
        df.dropna(subset=["nav_date", "nav_value"])
          .drop_duplicates()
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
    return crawl_vcbf_navmark()
