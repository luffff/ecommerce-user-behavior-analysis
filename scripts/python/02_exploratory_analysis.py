# -*- coding: utf-8 -*-
"""
02_exploratory_analysis.py
==========================
Exploratory data analysis and visualization.

Generates six visualizations covering:
- User profile (age, gender, device, OS, market, source)
- New vs returning user comparison
- Channel analysis (conversion rate, browsing depth)
- Device & OS conversion comparison
- Age & market conversion
- New user ratio by channel

Input:  data/cleaned/user_behavior_cleaned.csv
Output: output/figures/01_user_profile.png through 06_new_user_by_channel.png
"""

import pandas as pd
import numpy as np
import os
import sys
import warnings
warnings.filterwarnings("ignore")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import PROJECT_ROOT, DATA_CLEANED, FIG_DIR, setup_logger, setup_matplotlib

setup_matplotlib()
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")
logger = setup_logger("02_exploratory_analysis")

CLEANED_PATH = os.path.join(DATA_CLEANED, "user_behavior_cleaned.csv")


def load_data(path: str) -> pd.DataFrame:
    logger.info("Loading cleaned data from: %s", path)
    df = pd.read_csv(path)
    logger.info("Data loaded: %d rows, %d columns", df.shape[0], df.shape[1])
    return df


def plot_user_profile(df: pd.DataFrame) -> str:
    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    colors = ["#4C72B0", "#DD8452", "#55A868", "#C44E52"]

    axes[0, 0].hist(df["age"], bins=40, color="#4C72B0", edgecolor="white", alpha=0.8)
    axes[0, 0].set_title("Age Distribution", fontsize=13)
    axes[0, 0].set_xlabel("Age"); axes[0, 0].set_ylabel("Count")

    sex_counts = df["sex"].value_counts()
    axes[0, 1].bar(sex_counts.index, sex_counts.values, color=colors[:len(sex_counts)])
    axes[0, 1].set_title("Gender Distribution", fontsize=13)
    axes[0, 1].set_ylabel("Count")
    for i, v in enumerate(sex_counts.values):
        axes[0, 1].text(i, v + 500, f"{v/len(df)*100:.1f}%", ha="center", fontsize=10)

    market_counts = df["market"].value_counts().sort_index()
    axes[0, 2].bar(market_counts.index.astype(str), market_counts.values, color="#55A868")
    axes[0, 2].set_title("Market Distribution", fontsize=13)
    axes[0, 2].set_xlabel("Market"); axes[0, 2].set_ylabel("Count")
    for i, v in enumerate(market_counts.values):
        axes[0, 2].text(i, v + 500, f"{v/len(df)*100:.1f}%", ha="center", fontsize=9)

    device_counts = df["device"].value_counts()
    axes[1, 0].bar(device_counts.index, device_counts.values, color=["#4C72B0", "#DD8452", "#C0C0C0"])
    axes[1, 0].set_title("Device Distribution", fontsize=13)
    axes[1, 0].set_ylabel("Count")
    for i, v in enumerate(device_counts.values):
        axes[1, 0].text(i, v + 500, f"{v/len(df)*100:.1f}%", ha="center", fontsize=10)

    os_counts = df["operative_system"].value_counts()
    axes[1, 1].bar(os_counts.index, os_counts.values, color=sns.color_palette("Set2", len(os_counts)))
    axes[1, 1].set_title("OS Distribution", fontsize=13)
    axes[1, 1].tick_params(axis="x", rotation=30)
    axes[1, 1].set_ylabel("Count")

    source_counts = df["source"].value_counts()
    axes[1, 2].bar(source_counts.index, source_counts.values, color=["#4C72B0", "#55A868", "#C44E52", "#C0C0C0"])
    axes[1, 2].set_title("Traffic Source Distribution", fontsize=13)
    axes[1, 2].set_ylabel("Count")
    for i, v in enumerate(source_counts.values):
        axes[1, 2].text(i, v + 500, f"{v/len(df)*100:.1f}%", ha="center", fontsize=10)

    plt.tight_layout()
    path = os.path.join(FIG_DIR, "01_user_profile.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    logger.info("Saved: %s", path)
    return path


def plot_new_vs_returning(df: pd.DataFrame) -> str:
    fig, axes = plt.subplots(1, 3, figsize=(16, 5))

    new_user_stats = df.groupby("new_user")["total_pages_visited"].mean()
    axes[0].bar(["Returning", "New"], new_user_stats.values, color=["#4C72B0", "#55A868"])
    axes[0].set_title("Avg Pages Visited by User Type", fontsize=13)
    axes[0].set_ylabel("Avg Pages")

    conversion_stats = df.groupby("new_user")["is_converted"].mean() * 100
    axes[1].bar(["Returning", "New"], conversion_stats.values, color=["#4C72B0", "#55A868"])
    axes[1].set_title("Conversion Rate by User Type", fontsize=13)
    axes[1].set_ylabel("Conversion Rate (%)")

    stages = ["listing_page", "product_page", "payment_page", "confirmation_page"]
    new_users = df[df["new_user"] == 1]
    old_users = df[df["new_user"] == 0]
    x = np.arange(len(stages))
    width = 0.35
    new_rates = [new_users[s].mean() * 100 for s in stages]
    old_rates = [old_users[s].mean() * 100 for s in stages]
    stage_labels = ["Listing", "Product", "Payment", "Confirmation"]
    axes[2].bar(x - width / 2, old_rates, width, label="Returning", color="#4C72B0")
    axes[2].bar(x + width / 2, new_rates, width, label="New", color="#55A868")
    axes[2].set_xticks(x)
    axes[2].set_xticklabels(stage_labels)
    axes[2].set_title("Stage Reach Rate by User Type", fontsize=13)
    axes[2].set_ylabel("Reach Rate (%)")
    axes[2].legend()

    plt.tight_layout()
    path = os.path.join(FIG_DIR, "02_new_vs_returning.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    logger.info("Saved: %s", path)
    return path


def plot_channel_analysis(df: pd.DataFrame) -> str:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    channel_conversion = df.groupby("source")["is_converted"].mean().sort_values(ascending=False) * 100
    colors_ch = ["#55A868" if v == channel_conversion.max() else "#4C72B0" for v in channel_conversion.values]
    axes[0].bar(channel_conversion.index, channel_conversion.values, color=colors_ch)
    axes[0].set_title("Conversion Rate by Channel", fontsize=13)
    axes[0].set_ylabel("Conversion Rate (%)")
    for i, v in enumerate(channel_conversion.values):
        axes[0].text(i, v + 0.1, f"{v:.2f}%", ha="center", fontsize=10)

    channel_depth = df.groupby("source")["total_pages_visited"].mean().sort_values(ascending=False)
    axes[1].bar(channel_depth.index, channel_depth.values, color="#DD8452")
    axes[1].set_title("Avg Pages Visited by Channel", fontsize=13)
    axes[1].set_ylabel("Avg Pages")

    plt.tight_layout()
    path = os.path.join(FIG_DIR, "03_channel_analysis.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    logger.info("Saved: %s", path)
    return path


def plot_device_os_conversion(df: pd.DataFrame) -> str:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    device_conv = df.groupby("device")["is_converted"].mean() * 100
    axes[0].bar(device_conv.index, device_conv.values, color=["#4C72B0", "#DD8452", "#C0C0C0"])
    axes[0].set_title("Conversion Rate by Device", fontsize=13)
    axes[0].set_ylabel("Conversion Rate (%)")
    for i, v in enumerate(device_conv.values):
        axes[0].text(i, v + 0.1, f"{v:.2f}%", ha="center", fontsize=10)

    os_conv = df.groupby("operative_system")["is_converted"].mean().sort_values(ascending=False) * 100
    axes[1].bar(os_conv.index, os_conv.values, color=sns.color_palette("Set2", len(os_conv)))
    axes[1].set_title("Conversion Rate by OS", fontsize=13)
    axes[1].tick_params(axis="x", rotation=30)
    axes[1].set_ylabel("Conversion Rate (%)")

    plt.tight_layout()
    path = os.path.join(FIG_DIR, "04_device_os_conversion.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    logger.info("Saved: %s", path)
    return path


def plot_age_market_conversion(df: pd.DataFrame) -> str:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    age_conv = df.groupby("age_group")["is_converted"].mean() * 100
    axes[0].bar(age_conv.index.astype(str), age_conv.values, color="#55A868")
    axes[0].set_title("Conversion Rate by Age Group", fontsize=13)
    axes[0].set_xlabel("Age Group"); axes[0].set_ylabel("Conversion Rate (%)")
    for i, v in enumerate(age_conv.values):
        axes[0].text(i, v + 0.1, f"{v:.2f}%", ha="center", fontsize=10)

    market_conv = df.groupby("market")["is_converted"].mean() * 100
    axes[1].bar(market_conv.index.astype(str), market_conv.values, color="#4C72B0")
    axes[1].set_title("Conversion Rate by Market", fontsize=13)
    axes[1].set_xlabel("Market"); axes[1].set_ylabel("Conversion Rate (%)")
    for i, v in enumerate(market_conv.values):
        axes[1].text(i, v + 0.1, f"{v:.2f}%", ha="center", fontsize=10)

    plt.tight_layout()
    path = os.path.join(FIG_DIR, "05_age_market_conversion.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    logger.info("Saved: %s", path)
    return path


def plot_new_user_by_channel(df: pd.DataFrame) -> str:
    fig, ax = plt.subplots(figsize=(8, 5))
    source_new = df.groupby("source")["new_user"].mean() * 100
    ax.bar(source_new.index, source_new.values, color="#C44E52")
    ax.set_title("New User Ratio by Channel", fontsize=13)
    ax.set_ylabel("New User Ratio (%)")
    for i, v in enumerate(source_new.values):
        ax.text(i, v + 0.5, f"{v:.1f}%", ha="center", fontsize=10)

    plt.tight_layout()
    path = os.path.join(FIG_DIR, "06_new_user_by_channel.png")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    logger.info("Saved: %s", path)
    return path


def main() -> None:
    logger.info("=" * 50)
    logger.info("START: Exploratory Data Analysis")
    logger.info("=" * 50)

    df = load_data(CLEANED_PATH)

    plot_user_profile(df)
    plot_new_vs_returning(df)
    plot_channel_analysis(df)
    plot_device_os_conversion(df)
    plot_age_market_conversion(df)
    plot_new_user_by_channel(df)

    channel_conversion = df.groupby("source")["is_converted"].mean().sort_values(ascending=False) * 100
    device_conv = df.groupby("device")["is_converted"].mean() * 100

    logger.info("Total users: %d", len(df))
    logger.info("New user ratio: %.1f%%", df["new_user"].mean() * 100)
    logger.info("Avg age: %.1f", df["age"].mean())
    logger.info("Overall conversion: %.2f%%", df["is_converted"].mean() * 100)
    logger.info("Avg pages visited: %.2f", df["total_pages_visited"].mean())
    logger.info("Channel conversion rates:")
    for ch, rate in channel_conversion.items():
        logger.info("  %s: %.2f%%", ch, rate)
    logger.info("Device conversion rates:")
    for dev, rate in device_conv.items():
        logger.info("  %s: %.2f%%", dev, rate)

    logger.info("=" * 50)
    logger.info("END: EDA complete. %d figures saved.", 6)
    logger.info("=" * 50)


if __name__ == "__main__":
    main()
