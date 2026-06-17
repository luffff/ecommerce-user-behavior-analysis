-- ===================================================
-- 03_advanced_queries.sql
-- 功能：高级 SQL 查询模式展示 —— 适用于数据分析岗面试技能展示
-- 涵盖窗口函数（RANK/LAG/NTILE/LEAD/FIRST_VALUE）、CTE 链式计算、
-- ROLLUP 多维下钻、CASE WHEN 行转列、用户分层、路径分析等
-- ===================================================

USE ecommerce_analysis;

-- ================================================================
-- 1. 窗口函数：渠道×设备转化率排名（RANK + DENSE_RANK）
-- 展示排名的差异：RANK 有并列时跳号，DENSE_RANK 不跳号
-- ================================================================
SELECT
    source,
    device,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate,
    RANK() OVER (ORDER BY AVG(is_converted) DESC) AS rank_skip,
    DENSE_RANK() OVER (ORDER BY AVG(is_converted) DESC) AS dense_rank_no_skip
FROM user_behavior
WHERE device != 'unknown'
GROUP BY source, device
ORDER BY conversion_rate DESC;

-- ================================================================
-- 2. LAG 窗口函数递推计算各环节流失率
-- 展示 LAG 在步骤分析中的应用
-- ================================================================
WITH funnel_steps AS (
    SELECT 'Home' AS stage, COUNT(*) AS user_count FROM user_behavior
    UNION ALL
    SELECT 'Listing', SUM(listing_page) FROM user_behavior
    UNION ALL
    SELECT 'Product', SUM(product_page) FROM user_behavior
    UNION ALL
    SELECT 'Payment', SUM(payment_page) FROM user_behavior
    UNION ALL
    SELECT 'Confirmation', SUM(confirmation_page) FROM user_behavior
)
SELECT
    stage,
    user_count,
    LAG(user_count) OVER (ORDER BY FIELD(stage, 'Home','Listing','Product','Payment','Confirmation'))
        AS previous_stage_users,
    ROUND((1 - user_count / LAG(user_count) OVER (
        ORDER BY FIELD(stage, 'Home','Listing','Product','Payment','Confirmation')
    )) * 100, 2) AS drop_rate_percent,
    ROUND(user_count / FIRST_VALUE(user_count) OVER (
        ORDER BY FIELD(stage, 'Home','Listing','Product','Payment','Confirmation')
      ) * 100, 2) AS retention_from_first
FROM funnel_steps;

-- ================================================================
-- 3. CASE WHEN 用户分层（RFM 风格）
-- ================================================================
SELECT
    user_segment,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate,
    ROUND(AVG(total_pages_visited), 2) AS avg_pages
FROM (
    SELECT *,
        CASE
            WHEN total_pages_visited >= 8 AND is_converted = 1 THEN 'High Value'
            WHEN total_pages_visited >= 5 OR is_converted = 1 THEN 'Medium Value'
            ELSE 'Low Value'
        END AS user_segment
    FROM user_behavior
) AS segmented
GROUP BY user_segment
ORDER BY conversion_rate DESC;

-- ================================================================
-- 4. NTILE 四分位：浏览深度分组 vs 转化率
-- ================================================================
SELECT
    pages_tile,
    COUNT(*) AS user_count,
    MIN(total_pages_visited) AS min_pages,
    MAX(total_pages_visited) AS max_pages,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate
FROM (
    SELECT total_pages_visited, is_converted,
           NTILE(4) OVER (ORDER BY total_pages_visited) AS pages_tile
    FROM user_behavior
) AS tiled
GROUP BY pages_tile
ORDER BY pages_tile;

-- ================================================================
-- 5. ROLLUP 多维下钻：市场 × 新老用户（含小计行）
-- ================================================================
SELECT
    CASE WHEN market IS NULL THEN 'ALL Markets' ELSE CAST(market AS CHAR) END AS market_label,
    CASE
        WHEN new_user IS NULL THEN 'ALL User Types'
        WHEN new_user = 0 THEN 'Returning'
        ELSE 'New'
    END AS user_type,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate,
    ROUND(AVG(total_pages_visited), 2) AS avg_pages_visited
FROM user_behavior
GROUP BY market, new_user WITH ROLLUP
ORDER BY market IS NULL, market, new_user IS NULL, new_user;

-- ================================================================
-- 6. CASE WHEN 行转列：各渠道在不同市场的转化率矩阵
-- ================================================================
SELECT
    source,
    ROUND(AVG(CASE WHEN market = 1 THEN is_converted END) * 100, 2) AS market_1_conv,
    ROUND(AVG(CASE WHEN market = 2 THEN is_converted END) * 100, 2) AS market_2_conv,
    ROUND(AVG(CASE WHEN market = 3 THEN is_converted END) * 100, 2) AS market_3_conv,
    ROUND(AVG(CASE WHEN market = 4 THEN is_converted END) * 100, 2) AS market_4_conv,
    COUNT(*) AS total_users,
    ROUND(AVG(is_converted) * 100, 2) AS overall_conv
FROM user_behavior
GROUP BY source
ORDER BY overall_conv DESC;

-- ================================================================
-- 7. CTE + 标量子查询：各渠道表现与整体平均的对比
-- ================================================================
WITH source_stats AS (
    SELECT
        source,
        COUNT(*) AS total,
        SUM(new_user) AS new_users,
        SUM(is_converted) AS conversions,
        ROUND(AVG(total_pages_visited), 2) AS avg_depth
    FROM user_behavior
    GROUP BY source
)
SELECT
    source,
    total,
    new_users,
    ROUND(new_users / total * 100, 2) AS new_user_pct,
    conversions,
    ROUND(conversions / total * 100, 2) AS conv_rate,
    avg_depth,
    ROUND(avg_depth - (SELECT AVG(total_pages_visited) FROM user_behavior), 2) AS depth_diff_from_avg,
    ROUND(conversions / total * 100 -
        (SELECT AVG(is_converted) * 100 FROM user_behavior), 2) AS conv_diff_from_avg
FROM source_stats
ORDER BY conversions DESC;

-- ================================================================
-- 8. ROW_NUMBER 数据去重：检查重复会话
-- ================================================================
WITH numbered AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY new_user, age, sex, market, device, total_pages_visited
            ORDER BY confirmation_page DESC, payment_page DESC
        ) AS rn
    FROM user_behavior
)
SELECT 'Duplicate Check' AS check_type,
       COUNT(*) AS total_rows,
       SUM(CASE WHEN rn > 1 THEN 1 ELSE 0 END) AS duplicates_found
FROM numbered;

-- ================================================================
-- 9. UNION ALL 多维度转化率汇总表（适合导出 Power BI）
-- ================================================================
SELECT 'Overall' AS dimension, 'All' AS value,
    COUNT(*) AS user_count, ROUND(AVG(is_converted)*100, 2) AS conv_rate
FROM user_behavior
UNION ALL
SELECT 'Gender', sex, COUNT(*), ROUND(AVG(is_converted)*100, 2) FROM user_behavior GROUP BY sex
UNION ALL
SELECT 'Device', device, COUNT(*), ROUND(AVG(is_converted)*100, 2) FROM user_behavior GROUP BY device
UNION ALL
SELECT 'Source', source, COUNT(*), ROUND(AVG(is_converted)*100, 2) FROM user_behavior GROUP BY source
UNION ALL
SELECT 'Age Group', age_group, COUNT(*), ROUND(AVG(is_converted)*100, 2) FROM user_behavior GROUP BY age_group
UNION ALL
SELECT 'Market', CAST(market AS CHAR), COUNT(*), ROUND(AVG(is_converted)*100, 2) FROM user_behavior GROUP BY market
UNION ALL
SELECT 'OS', operative_system, COUNT(*), ROUND(AVG(is_converted)*100, 2) FROM user_behavior GROUP BY operative_system
ORDER BY dimension, conv_rate DESC;

-- ================================================================
-- 10. 页面路径组合模式分析
-- ================================================================
SELECT
    path_pattern,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate
FROM (
    SELECT
        CASE
            WHEN listing_page = 0 THEN 'home_only'
            WHEN listing_page = 1 AND product_page = 0 THEN 'listing_only'
            WHEN listing_page = 1 AND product_page = 1 AND payment_page = 0 THEN 'listing_to_product'
            WHEN product_page = 1 AND payment_page = 1 AND confirmation_page = 0 THEN 'listing_to_payment'
            WHEN confirmation_page = 1 THEN 'full_purchase'
            ELSE 'other_path'
        END AS path_pattern,
        is_converted
    FROM user_behavior
) AS paths
GROUP BY path_pattern
ORDER BY conversion_rate DESC;

-- ================================================================
-- 11. FIRST_VALUE / LAST_VALUE：各渠道最优/最差设备
-- ================================================================
SELECT DISTINCT
    source,
    FIRST_VALUE(device) OVER (PARTITION BY source ORDER BY AVG(is_converted) DESC) AS best_device,
    FIRST_VALUE(ROUND(AVG(is_converted)*100, 2)) OVER (PARTITION BY source ORDER BY AVG(is_converted) DESC) AS best_conv,
    LAST_VALUE(device) OVER (PARTITION BY source ORDER BY AVG(is_converted) DESC
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS worst_device,
    LAST_VALUE(ROUND(AVG(is_converted)*100, 2)) OVER (PARTITION BY source ORDER BY AVG(is_converted) DESC
        ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS worst_conv
FROM user_behavior
WHERE device != 'unknown'
GROUP BY source, device
ORDER BY source;
