import time
import pandas as pd
from crawl.utils.selenium_driver import create_chrome_driver
from selenium.webdriver.chrome.service import Service

from datetime import datetime, date

FUND_NAME = "VEIL"
WEBSITE = "veil.uk"


def crawl_veil() -> pd.DataFrame:
    driver = create_chrome_driver()

    try:
        driver.get("https://www.veil.uk/the-fund/")
        time.sleep(8)

        result = driver.execute_script("""
            const lines = document.body.innerText
                .split('\\n')
                .map(l => l.replace(/\\s+/g, ' ').trim())
                .filter(Boolean);

            for (let i = 0; i < lines.length; i++) {
                if (lines[i].toLowerCase().includes('nav/share')) {

                    let date = null;
                    let nav = null;

                    for (let j = i + 1; j < i + 8 && j < lines.length; j++) {

                        if (lines[j].toLowerCase().startsWith('as of')) {
                            date = lines[j].replace(/as of/i, '').trim();
                        }

                        if (/^£\\s*\\d+(\\.\\d+)?$/.test(lines[j])) {
                            nav = lines[j].replace(' ', '');
                        }

                        if (date && nav) {
                            return { date: date, nav: nav };
                        }
                    }
                }
            }
            return null;
        """)
    finally:
        driver.quit()

    # ===== KHÔNG CRAWL ĐƯỢC =====
    if not result:
        return pd.DataFrame(columns=[
            "nav_date",
            "nav_value",
            "currency",
            "fund_name",
            "website",
            "import_date"
        ])

    nav_date = datetime.strptime(
        result["date"], "%d/%m/%Y"
    ).date()

    nav_value = float(result["nav"].replace("£", ""))

    df = pd.DataFrame([{
        "nav_date": nav_date,
        "nav_value": nav_value,
        "currency": "GBP",
        "fund_name": FUND_NAME,
        "website": WEBSITE,
        "import_date": date.today()
    }])

    return df


# ===== AUTO GENERATED FOR AIRFLOW =====
def crawl():
    df = crawl_veil()

    return df[[
        "nav_date",
        "nav_value",
        "currency",
        "fund_name",
        "website",
        "import_date"
    ]]
