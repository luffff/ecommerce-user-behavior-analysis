# -*- coding: utf-8 -*-
"""
03_funnel_analysis.py
User conversion funnel analysis + funnel visualization
Input: data/cleaned/user_behavior_cleaned.csv
Output: output/figures/funnel_*.png
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEANED_PATH = os.path.join(PROJECT_ROOT, 'data', 'cleaned', 'user_behavior_cleaned.csv')
FIGURES_DIR = os.path.join(PROJECT_ROOT, 'output', 'figures')

df = pd.read_csv(CLEANED_PATH)
print(f'Data loaded: {df.shape[0]} rows')

# ============ 1. Overall Funnel ============
print('\n>>> 1. Overall Funnel')

funnel_stages = ['home_page', 'listing_page', 'product_page', 'payment_page', 'confirmation_page']
stage_labels = ['Home', 'Listing', 'Product', 'Payment', 'Confirmation']

total_users = len(df)
funnel_data = []
prev_count = total_users

print(f'{"Stage":<20s} {"Users":>8s} {"Pct":>8s} {"Drop":>8s}')
print('-' * 48)
for i, stage in enumerate(funnel_stages):
    if i == 0:
        count = total_users
        drop_rate = 0.0
    else:
        count = int(df[stage].sum())
        drop_rate = (1 - count / prev_count) * 100
    pct = count / total_users * 100
    funnel_data.append({'stage': stage_labels[i], 'count': count, 'pct': pct})
    print(f'{stage_labels[i]:<20s} {count:>8,} {pct:>7.2f}% {drop_rate:>7.1f}%')
    prev_count = count

# Draw funnel chart
fig, ax = plt.subplots(figsize=(10, 7))
counts = [d['count'] for d in funnel_data]
labels = [d['stage'] for d in funnel_data]
pcts = [f'{d["pct"]:.2f}%' for d in funnel_data]

max_count = counts[0]
colors_list = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#3B1F2B']

for i, (cnt, lbl, pct) in enumerate(zip(counts, labels, pcts)):
    width = cnt / max_count * 0.8
    left = (1 - width) / 2
    ax.barh(1 - i * 0.18, width, left=left, height=0.12, color=colors_list[i % len(colors_list)],
            edgecolor='white', linewidth=1.5)
    ax.text(0.5, 1 - i * 0.18, lbl, ha='center', va='bottom', fontsize=13, fontweight='bold')
    ax.text(0.5, 1 - i * 0.18 - 0.04, f'{cnt:,} users ({pct})', ha='center', va='top', fontsize=11, color='black')

ax.set_xlim(0, 1)
ax.set_ylim(-0.2, 1.2)
ax.axis('off')
ax.set_title('User Conversion Funnel', fontsize=16, fontweight='bold', pad=20)

plt.tight_layout()
path = os.path.join(FIGURES_DIR, 'funnel_overall.png')
fig.savefig(path, dpi=150, bbox_inches='tight')
plt.close()
print(f'\n    [Saved] funnel_overall.png')

print(f'\nKey findings:')
print(f'    Overall conversion rate: {funnel_data[-1]["pct"]:.2f}%')
max_drop_idx = 0
max_drop_val = 0
for i in range(1, len(funnel_stages)):
    stage_from = funnel_stages[i-1]
    stage_to = funnel_stages[i]
    if i == 1:
        from_count = total_users
    else:
        from_count = int(df[stage_from].sum())
    to_count = int(df[stage_to].sum())
    drop = (1 - to_count / from_count) * 100
    if drop > max_drop_val:
        max_drop_val = drop
        max_drop_idx = i

print(f'    Biggest drop: {stage_labels[max_drop_idx-1]} -> {stage_labels[max_drop_idx]}: {max_drop_val:.1f}%')

# ============ 2. Funnel by Channel ============
print('\n>>> 2. Funnel by Channel')

channels = df['source'].unique()
fig, axes = plt.subplots(1, len(channels), figsize=(5 * len(channels), 6))
if len(channels) == 1:
    axes = [axes]

for ax, ch in zip(axes, channels):
    sub = df[df['source'] == ch]
    n = len(sub)
    ch_counts = [n] + [int(sub[c].sum()) for c in funnel_stages[1:]]

    max_w = ch_counts[0]
    for i, (cnt, pct) in enumerate(zip(ch_counts, [c/n*100 for c in ch_counts])):
        width = cnt / max_w * 0.7
        left = (1 - width) / 2
        ax.barh(1 - i * 0.2, width, left=left, height=0.15,
                color=colors_list[i % len(colors_list)], edgecolor='white')
        ax.text(0.5, 1 - i * 0.2, f'{cnt:,} ({pct:.1f}%)',
                ha='center', va='center', fontsize=10, fontweight='bold',
                color='white' if pct > 30 else 'black')

    ax.set_xlim(0, 1)
    ax.set_ylim(-0.2, 1.2)
    ax.axis('off')
    ax.set_title(f'Channel: {ch}', fontsize=13, fontweight='bold')

plt.suptitle('Conversion Funnel by Channel', fontsize=15, fontweight='bold')
plt.tight_layout()
path = os.path.join(FIGURES_DIR, 'funnel_by_channel.png')
fig.savefig(path, dpi=150, bbox_inches='tight')
plt.close()
print(f'    [Saved] funnel_by_channel.png')

# ============ 3. Funnel by Device ============
print('\n>>> 3. Funnel by Device')

devices = df['device'].unique()
fig, axes = plt.subplots(1, len(devices), figsize=(5 * len(devices), 6))
if len(devices) == 1:
    axes = [axes]

for ax, dev in zip(axes, devices):
    sub = df[df['device'] == dev]
    n = len(sub)
    dev_counts = [n] + [int(sub[c].sum()) for c in funnel_stages[1:]]

    max_w = dev_counts[0]
    for i, (cnt, pct) in enumerate(zip(dev_counts, [c/n*100 for c in dev_counts])):
        width = cnt / max_w * 0.7
        left = (1 - width) / 2
        ax.barh(1 - i * 0.2, width, left=left, height=0.15,
                color=colors_list[i % len(colors_list)], edgecolor='white')
        ax.text(0.5, 1 - i * 0.2, f'{cnt:,} ({pct:.1f}%)',
                ha='center', va='center', fontsize=10, fontweight='bold',
                color='white' if pct > 30 else 'black')

    ax.set_xlim(0, 1)
    ax.set_ylim(-0.2, 1.2)
    ax.axis('off')
    ax.set_title(f'Device: {dev}', fontsize=13, fontweight='bold')

plt.suptitle('Conversion Funnel by Device', fontsize=15, fontweight='bold')
plt.tight_layout()
path = os.path.join(FIGURES_DIR, 'funnel_by_device.png')
fig.savefig(path, dpi=150, bbox_inches='tight')
plt.close()
print(f'    [Saved] funnel_by_device.png')

# ============ 4. New vs Returning Funnel ============
print('\n>>> 4. New vs Returning Funnel')

fig, axes = plt.subplots(1, 2, figsize=(10, 6))
for ax, (label, group) in zip(axes, [('Returning', 0), ('New', 1)]):
    sub = df[df['new_user'] == group]
    n = len(sub)
    grp_counts = [n] + [int(sub[c].sum()) for c in funnel_stages[1:]]

    max_w = grp_counts[0]
    for i, (cnt, pct) in enumerate(zip(grp_counts, [c/n*100 for c in grp_counts])):
        width = cnt / max_w * 0.7
        left = (1 - width) / 2
        ax.barh(1 - i * 0.2, width, left=left, height=0.15,
                color=colors_list[i % len(colors_list)], edgecolor='white')
        ax.text(0.5, 1 - i * 0.2, f'{cnt:,} ({pct:.1f}%)',
                ha='center', va='center', fontsize=10, fontweight='bold',
                color='white' if pct > 30 else 'black')
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.2, 1.2)
    ax.axis('off')
    ax.set_title(f'User: {label}', fontsize=13, fontweight='bold')

plt.suptitle('Conversion Funnel: New vs Returning Users', fontsize=15, fontweight='bold')
plt.tight_layout()
path = os.path.join(FIGURES_DIR, 'funnel_new_vs_returning.png')
fig.savefig(path, dpi=150, bbox_inches='tight')
plt.close()
print(f'    [Saved] funnel_new_vs_returning.png')

# ============ 5. Grouped Conversion Comparison ============
print('\n>>> 5. Grouped Conversion Comparison')

fig, axes = plt.subplots(1, 3, figsize=(16, 5))

# 5a. Channel
ch_conv = df.groupby('source')['is_converted'].mean().sort_values(ascending=False) * 100
ax = axes[0]
bars = ax.bar(ch_conv.index, ch_conv.values, color=['#55A868', '#4C72B0', '#DD8452', '#C0C0C0'])
ax.set_title('Conversion Rate by Channel', fontsize=13)
ax.set_ylabel('Conversion Rate (%)')
for bar, val in zip(bars, ch_conv.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
            f'{val:.2f}%', ha='center', fontsize=10)

# 5b. Device
dev_conv = df.groupby('device')['is_converted'].mean() * 100
ax = axes[1]
bars = ax.bar(dev_conv.index, dev_conv.values, color=['#4C72B0', '#DD8452', '#C0C0C0'])
ax.set_title('Conversion Rate by Device', fontsize=13)
ax.set_ylabel('Conversion Rate (%)')
for bar, val in zip(bars, dev_conv.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
            f'{val:.2f}%', ha='center', fontsize=10)

# 5c. User Type
type_conv = df.groupby('new_user')['is_converted'].mean() * 100
ax = axes[2]
bars = ax.bar(['Returning', 'New'], type_conv.values, color=['#4C72B0', '#55A868'])
ax.set_title('Conversion Rate by User Type', fontsize=13)
ax.set_ylabel('Conversion Rate (%)')
for bar, val in zip(bars, type_conv.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
            f'{val:.2f}%', ha='center', fontsize=10)

plt.tight_layout()
path = os.path.join(FIGURES_DIR, 'funnel_conversion_comparison.png')
fig.savefig(path, dpi=150, bbox_inches='tight')
plt.close()
print(f'    [Saved] funnel_conversion_comparison.png')

# ============ 6. Summary ============
print('\n' + '=' * 60)
print('Funnel Analysis Summary')
print('=' * 60)
overall_cr = funnel_data[-1]["pct"]
print(f'Overall conversion rate: {overall_cr:.2f}%')
for i, lbl in enumerate(stage_labels):
    d = funnel_data[i]
    print(f'  {lbl}: {d["count"]:,} users ({d["pct"]:.2f}%)')
print(f'\nBiggest drop: {stage_labels[max_drop_idx-1]} -> {stage_labels[max_drop_idx]} ({max_drop_val:.1f}%)')
print('\n>>> 03_funnel_analysis.py completed!')
