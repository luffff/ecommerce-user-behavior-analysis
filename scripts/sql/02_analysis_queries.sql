-- ===================================================
-- 02_analysis_queries.sql
-- 功能：SQL 分析查询 - 漏斗、渠道、用户画像
-- ===================================================

USE ecommerce_analysis;

-- ============ 1. 整体转化漏斗 ============
-- 使用 SUM 聚合计算各阶段用户数
SELECT
    COUNT(*) AS home_users,
    SUM(listing_page) AS listing_users,
    SUM(product_page) AS product_users,
    SUM(payment_page) AS payment_users,
    SUM(confirmation_page) AS confirmed_users,
    ROUND(SUM(confirmation_page) / COUNT(*) * 100, 2) AS overall_conversion_rate
FROM user_behavior;

-- 各环节流失率
WITH funnel AS (
    SELECT
        COUNT(*) AS stage_home,
        SUM(listing_page) AS stage_listing,
        SUM(product_page) AS stage_product,
        SUM(payment_page) AS stage_payment,
        SUM(confirmation_page) AS stage_confirmation
    FROM user_behavior
)
SELECT
    'home_to_listing' AS stage,
    ROUND((1 - stage_listing / stage_home) * 100, 2) AS drop_rate
FROM funnel
UNION ALL
SELECT 'listing_to_product',
    ROUND((1 - stage_product / stage_listing) * 100, 2)
FROM funnel
UNION ALL
SELECT 'product_to_payment',
    ROUND((1 - stage_payment / stage_product) * 100, 2)
FROM funnel
UNION ALL
SELECT 'payment_to_confirmation',
    ROUND((1 - stage_confirmation / stage_payment) * 100, 2)
FROM funnel;

-- ============ 2. 渠道分析 ============
-- 2a. 各渠道转化率排名
SELECT
    source,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate,
    ROUND(AVG(total_pages_visited), 2) AS avg_pages_visited,
    ROUND(AVG(age), 1) AS avg_age
FROM user_behavior
GROUP BY source
ORDER BY conversion_rate DESC;

-- 2b. 各渠道漏斗对比（用 CASE WHEN 做透视）
SELECT
    source,
    COUNT(*) AS total_users,
    ROUND(SUM(listing_page) / COUNT(*) * 100, 2) AS listing_reach_rate,
    ROUND(SUM(product_page) / COUNT(*) * 100, 2) AS product_reach_rate,
    ROUND(SUM(payment_page) / COUNT(*) * 100, 2) AS payment_reach_rate,
    ROUND(SUM(confirmation_page) / COUNT(*) * 100, 2) AS confirmation_reach_rate
FROM user_behavior
GROUP BY source;

-- ============ 3. 设备与 OS 分析 ============
-- 3a. 设备转化率
SELECT
    device,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate
FROM user_behavior
GROUP BY device
ORDER BY conversion_rate DESC;

-- 3b. 操作系统转化率
SELECT
    operative_system AS os,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate
FROM user_behavior
GROUP BY operative_system
ORDER BY conversion_rate DESC;

-- ============ 4. 新老用户对比 ============
SELECT
    CASE WHEN new_user = 1 THEN 'New' ELSE 'Returning' END AS user_type,
    COUNT(*) AS user_count,
    ROUND(AVG(total_pages_visited), 2) AS avg_pages,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate
FROM user_behavior
GROUP BY new_user;

-- ============ 5. 用户画像分析 ============
-- 5a. 性别转化率
SELECT
    sex,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate
FROM user_behavior
GROUP BY sex
ORDER BY conversion_rate DESC;

-- 5b. 市场转化率
SELECT
    market,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate
FROM user_behavior
GROUP BY market
ORDER BY market;

-- 5c. 年龄分组转化率
SELECT
    age_group,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate
FROM user_behavior
GROUP BY age_group
ORDER BY MIN(age);

-- ============ 6. 多维交叉分析 ============
-- 6a. 渠道 x 设备 转化率矩阵
SELECT
    source,
    device,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate
FROM user_behavior
GROUP BY source, device
ORDER BY conversion_rate DESC;

-- 6b. 市场 x 新老用户 转化率
SELECT
    market,
    CASE WHEN new_user = 1 THEN 'New' ELSE 'Returning' END AS user_type,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate
FROM user_behavior
GROUP BY market, new_user
ORDER BY market, user_type;

-- ============ 7. 高价值用户特征 ============
-- 转化用户的特征分布
SELECT
    'gender' AS dimension,
    sex AS value,
    COUNT(*) AS converted_users,
    ROUND(COUNT(*) / (SELECT COUNT(*) FROM user_behavior WHERE is_converted = 1) * 100, 2) AS pct
FROM user_behavior
WHERE is_converted = 1
GROUP BY sex
UNION ALL
SELECT 'device', device, COUNT(*),
    ROUND(COUNT(*) / (SELECT COUNT(*) FROM user_behavior WHERE is_converted = 1) * 100, 2)
FROM user_behavior
WHERE is_converted = 1
GROUP BY device
UNION ALL
SELECT 'source', source, COUNT(*),
    ROUND(COUNT(*) / (SELECT COUNT(*) FROM user_behavior WHERE is_converted = 1) * 100, 2)
FROM user_behavior
WHERE is_converted = 1
GROUP BY source
ORDER BY dimension, pct DESC;

-- 7b. 浏览深度与转化的关系
SELECT
    total_pages_visited,
    COUNT(*) AS user_count,
    ROUND(AVG(is_converted) * 100, 2) AS conversion_rate
FROM user_behavior
GROUP BY total_pages_visited
HAVING user_count > 100
ORDER BY total_pages_visited;
SELECT USER, HOST FROM MYSQL.USER