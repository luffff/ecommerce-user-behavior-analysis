# -*- coding: utf-8 -*-
"""
01_data_cleaning.py
===================
Data cleaning, quality reporting, and feature engineering.

This script performs the following:
1. Load raw user behavior data
2. Clean dirty values (unknown sex/device/source, outlier ages)
3. Engineer features (funnel stage, conversion label, age groups)
4. Save cleaned data and generate a data quality report

Input:  data/raw/用户行为分析.csv
Output: data/cleaned/user_behavior_cleaned.csv
        output/reports/data_quality_report.txt
"""

import pandas as pd
import numpy as np
import os
import sys

# Add project root to path for config import
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import (
    PROJECT_ROOT, DATA_RAW, DATA_CLEANED, FIG_DIR, RPT_DIR,
    setup_logger, PAGE_COLUMNS, CATEGORY_COLS
)

logger = setup_logger("01_data_cleaning")


def load_raw_data(path: str) -> pd.DataFrame:
    """Load the raw CSV file and log its dimensions.

    Args:
        path: Absolute path to the raw data CSV.

    Returns:
        DataFrame with raw data.
    """
    logger.info("Loading raw data from: %s", path)
    df = pd.read_csv(path)
    logger.info("Raw data dimensions: %d rows x %d columns", df.shape[0], df.shape[1])
    return df


def clean_dirty_values(df: pd.DataFrame) -> pd.DataFrame:
    """Recode 0-valued categorical columns as 'Unknown' and cap outlier ages.

    Args:
        df: Raw DataFrame.

    Returns:
        Cleaned DataFrame.
    """
    # sex
    mask_sex = df["sex"] == "0"
    df.loc[mask_sex, "sex"] = "Unknown"
    logger.info("sex=0 recoded as Unknown: %d rows", mask_sex.sum())

    # device
    mask_dev = df["device"] == "0"
    df.loc[mask_dev, "device"] = "unknown"
    logger.info("device=0 recoded as unknown: %d rows", mask_dev.sum())

    # operative_system
    mask_os = df["operative_system"] == "0"
    df.loc[mask_os, "operative_system"] = "unknown"
    logger.info("operative_system=0 recoded as unknown: %d rows", mask_os.sum())

    # source
    mask_src = df["source"] == "0"
    df.loc[mask_src, "source"] = "unknown"
    logger.info("source=0 recoded as unknown: %d rows", mask_src.sum())

    # age outliers
    mask_age = df["age"] > 100
    age_median = int(df.loc[df["age"] <= 100, "age"].median())
    df.loc[mask_age, "age"] = age_median
    logger.info("age > 100 imputed with median (%d): %d rows", age_median, mask_age.sum())

    return df


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Generate funnel_stage, is_converted, and age_group features.

    Args:
        df: Cleaned DataFrame.

    Returns:
        DataFrame with three new columns.
    """
    # Funnel stage: furthest page reached
    def get_funnel_stage(row):
        if row["confirmation_page"] == 1:
            return "confirmation"
        elif row["payment_page"] == 1:
            return "payment"
        elif row["product_page"] == 1:
            return "product"
        elif row["listing_page"] == 1:
            return "listing"
        return "home"

    df["funnel_stage"] = df.apply(get_funnel_stage, axis=1)
    logger.info("Funnel stage distribution:\n%s", df["funnel_stage"].value_counts().to_string())

    # Conversion flag
    df["is_converted"] = (df["confirmation_page"] == 1).astype(int)
    logger.info("Converted users: %d (%.2f%%)", df["is_converted"].sum(),
                df["is_converted"].mean() * 100)

    # Age groups
    bins = [0, 22, 30, 40, 100]
    labels = ["18-22", "23-30", "31-40", "40+"]
    df["age_group"] = pd.cut(df["age"], bins=bins, labels=labels, right=True)
    logger.info("Age group distribution:\n%s", df["age_group"].value_counts().to_string())

    return df


def generate_quality_report(df_raw: pd.DataFrame, df_clean: pd.DataFrame,
                            log_entries: list) -> str:
    """Write a data quality report to disk.

    Args:
        df_raw: Original DataFrame before cleaning.
        df_clean: Cleaned DataFrame.
        log_entries: List of quality log strings.

    Returns:
        Path to the written report file.
    """
    report_path = os.path.join(RPT_DIR, "data_quality_report.txt")
    os.makedirs(RPT_DIR, exist_ok=True)

    quality_lines = [
        "=" * 60,
        "Data Quality Report",
        "=" * 60,
        f"Raw data: {df_raw.shape[0]} rows, {df_raw.shape[1]} columns",
        "",
        "Missing values:",
        df_raw.isnull().sum().to_string(),
        "",
    ]
    quality_lines.extend(log_entries)
    quality_lines.append("")
    quality_lines.append(f"Cleaned data: {df_clean.shape[0]} rows, {df_clean.shape[1]} columns")
    quality_lines.append(f"New fields: funnel_stage, is_converted, age_group")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(quality_lines))

    logger.info("Quality report saved to: %s", report_path)
    return report_path


def main() -> None:
    """Orchestrate data cleaning pipeline."""
    logger.info("=" * 50)
    logger.info("START: Data Cleaning Pipeline")
    logger.info("=" * 50)

    # 1. Load
    raw_path = os.path.join(DATA_RAW, "用户行为分析.csv")
    df = load_raw_data(raw_path)
    df_raw_backup = df.copy()

    # 2. Report missing values
    logger.info("Missing value check:\n%s", df.isnull().sum().to_string())

    # 3. Clean
    quality_log = []
    df = clean_dirty_values(df)

    # 4. Feature engineering
    df = engineer_features(df)

    # 5. Save cleaned data
    clean_path = os.path.join(DATA_CLEANED, "user_behavior_cleaned.csv")
    os.makedirs(DATA_CLEANED, exist_ok=True)
    df.to_csv(clean_path, index=False, encoding="utf-8-sig")
    logger.info("Cleaned data saved: %s (%d rows, %d cols)",
                clean_path, df.shape[0], df.shape[1])

    # 6. Quality report
    generate_quality_report(df_raw_backup, df, quality_log)

    # 7. Summary
    logger.info("Summary statistics:")
    summary = df[["age", "sex", "market", "device", "source",
                   "total_pages_visited", "funnel_stage", "is_converted"]].describe(include="all")
    for line in str(summary).split("\n"):
        logger.info("  %s", line)

    logger.info("=" * 50)
    logger.info("END: Data Cleaning Pipeline")
    logger.info("=" * 50)


if __name__ == "__main__":
    main()
