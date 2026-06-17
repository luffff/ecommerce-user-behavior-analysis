# -*- coding: utf-8 -*-
"""
04_export_for_mysql.py
功能：导出清洗后数据为 MySQL 可导入格式
      并生成建库建表 SQL 的参考说明
输入：data/cleaned/user_behavior_cleaned.csv
输出：data/cleaned/user_behavior_for_mysql.csv
"""

import pandas as pd
import os

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLEANED_PATH = os.path.join(PROJECT_ROOT, 'data', 'cleaned', 'user_behavior_cleaned.csv')
MYSQL_EXPORT_PATH = os.path.join(PROJECT_ROOT, 'data', 'cleaned', 'user_behavior_for_mysql.csv')

df = pd.read_csv(CLEANED_PATH)

# 导出 CSV（utf-8 无 BOM，MySQL 友好格式）
df.to_csv(MYSQL_EXPORT_PATH, index=False, encoding='utf-8', sep=',')
print(f'导出完成: {MYSQL_EXPORT_PATH}')
print(f'行数: {df.shape[0]}, 列数: {df.shape[1]}')
print(f'列名: {list(df.columns)}')

# 输出建表参考
print('\n建表 SQL 参考列定义:')
col_defs = """
CREATE TABLE user_behavior (
    new_user INT,
    age INT,
    sex VARCHAR(20),
    market INT,
    device VARCHAR(20),
    operative_system VARCHAR(20),
    source VARCHAR(20),
    total_pages_visited INT,
    home_page INT,
    listing_page INT,
    product_page INT,
    payment_page INT,
    confirmation_page INT,
    funnel_stage VARCHAR(20),
    is_converted INT,
    age_group VARCHAR(10)
);
"""
print(col_defs)
print('>>> 04_export_for_mysql.py 执行完成!')
