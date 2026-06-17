"""
Project-wide configuration and logging setup.

Centralizes file paths, logger configuration, and matplotlib settings
for all analysis scripts. Import this module at the top of each script
instead of duplicating path logic.

Usage:
    from config import PROJECT_ROOT, LOG_DIR, FIG_DIR, setup_logger
    logger = setup_logger("analysis")
    logger.info("Processing started")
"""

import os
import logging
import sys
from typing import Optional

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_RAW = os.path.join(PROJECT_ROOT, "data", "raw")
DATA_CLEANED = os.path.join(PROJECT_ROOT, "data", "cleaned")
SCRIPTS_SQL = os.path.join(PROJECT_ROOT, "scripts", "sql")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "output")
FIG_DIR = os.path.join(OUTPUT_DIR, "figures")
RPT_DIR = os.path.join(OUTPUT_DIR, "reports")
LOG_DIR = os.path.join(OUTPUT_DIR, "logs")

for d in [DATA_CLEANED, FIG_DIR, RPT_DIR, LOG_DIR]:
    os.makedirs(d, exist_ok=True)

PAGE_COLUMNS = ["home_page", "listing_page", "product_page",
                "payment_page", "confirmation_page"]
STAGE_LABELS = ["Home", "Listing", "Product", "Payment", "Confirmation"]
CATEGORY_COLS = ["sex", "device", "operative_system", "source"]


def setup_logger(name: str, level: Optional[int] = None) -> logging.Logger:
    if level is None:
        level = logging.INFO
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if logger.handlers:
        return logger
    log_path = os.path.join(LOG_DIR, f"{name}.log")
    fh = logging.FileHandler(log_path, encoding="utf-8")
    fh.setLevel(level)
    fh.setFormatter(logging.Formatter(
        "%(asctime)s | %(name)s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    ))
    logger.addHandler(fh)
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(level)
    ch.setFormatter(logging.Formatter("%(levelname)-7s | %(message)s"))
    logger.addHandler(ch)
    return logger


def setup_matplotlib() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
