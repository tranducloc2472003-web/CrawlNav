import logging
import pandas as pd
from datetime import date,datetime
import os

from crawl.cophieu_vesaf import crawl as vesaf
from crawl.vff_nav import crawl as crawl_vff
from crawl.crawl_cb_vibf import crawl as crawl_vibf
from crawl.dcbftraiphieu import crawl as crawl_dcbf
from crawl.dcds_dragoncapital import crawl as crawl_dcds
from crawl.dcip import crawl as crawl_dcip
from crawl.etf import crawl as crawl_dws_etf
from crawl.EVESG import crawl as crawl_evesg
from crawl.kvietnam import crawl as crawl_kvietnam
from crawl.koreai import crawl as crawl_kim_vn30
from crawl.navcb_vcbf import crawl as crawl_vcbf
from crawl.phvsf import crawl as crawl_phvsf
from crawl.crawl_pyn import crawl as crawl_pyn
from crawl.quyabbf import crawl as crawl_abbf
from crawl.ssam import crawl as crawl_ssiam
from crawl.V00ENF import crawl as crawl_v00enf
from crawl.crawl_vaneck import crawl as crawl_vaneck
from crawl.vcambf import crawl as crawl_vcambf
from crawl.vietnamholding import crawl as crawl_vnh
from crawl.vmeff import crawl as crawl_vmeef
from crawl.vncapital_veof import crawl as crawl_veof
from crawl.vndiamond_nav import crawl as crawl_vndiamond
from crawl.vndiamond_vn30 import crawl as crawl_vn30
from crawl.crawl_yahoo import crawl as crawl_yahoo
from crawl.crawk_veil import crawl as veil
from db.postgres_writer import upsert_nav_dataframe

CRAWLERS = [
    vesaf,
    crawl_vff,
    crawl_vibf,
    crawl_dcbf,
    crawl_dcds,
    crawl_dcip,
    crawl_dws_etf,
    crawl_evesg,
    crawl_kvietnam,
    crawl_kim_vn30,
    crawl_vcbf,
    crawl_phvsf,
    crawl_pyn,
    crawl_abbf,
    crawl_ssiam,
    crawl_v00enf,
    crawl_vaneck,
    crawl_vcambf,
    crawl_vnh,
    crawl_vmeef,
    crawl_veof,
    crawl_vndiamond,
    crawl_vn30,
    crawl_yahoo,
    veil
]
logger = logging.getLogger(__name__)


def crawl_all_funds() -> pd.DataFrame:
    dfs = []

    logger.info(f"🚀 START CRAWLING {len(CRAWLERS)} FUNDS")

    for crawl_func in CRAWLERS:
        name = crawl_func.__name__
        try:
            df = crawl_func()

            if df is None or df.empty:
                logger.warning(f"⚠️ EMPTY: {name}")
                continue

            if "fund_name" not in df.columns or "nav_date" not in df.columns:
                raise ValueError(f"{name} missing required columns")

            dfs.append(df)
            logger.info(
                f"✅ OK: {name} | fund={df['fund_name'].iloc[0]} | rows={len(df)}"
            )

        except Exception:
            logger.exception(f"❌ FAIL: {name}")

    if not dfs:
        raise ValueError("❌ ALL CRAWLERS RETURN EMPTY")

    final_df = pd.concat(dfs, ignore_index=True)

    # =========================
    # ✅ EXPORT FULL HISTORY CSV
    # =========================
    os.makedirs("/opt/airflow/tmp", exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    csv_path = f"/opt/airflow/tmp/nav_full_history_{ts}.csv"

    final_df.to_csv(csv_path, index=False)
    logger.warning(f"📄 FULL HISTORY CSV EXPORTED: {csv_path}")
    logger.warning(f"📊 TOTAL ROWS: {len(final_df)}")

    return final_df

