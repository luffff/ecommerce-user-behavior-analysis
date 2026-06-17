-- ===================================================
-- 01_create_and_load.sql
-- 功能：创建数据库、建表、导入清洗后数据
-- 使用前请确保 MySQL 服务已启动
-- ===================================================

-- 1. 创建数据库
DROP DATABASE IF EXISTS ecommerce_analysis;
CREATE DATABASE ecommerce_analysis
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE ecommerce_analysis;

-- 2. 创建用户行为表
DROP TABLE IF EXISTS user_behavior;
CREATE TABLE user_behavior (
    id INT AUTO_INCREMENT PRIMARY KEY,
    new_user INT COMMENT '新用户标识: 0=老用户, 1=新用户',
    age INT COMMENT '年龄',
    sex VARCHAR(20) COMMENT '性别: Male/Female/Unknown',
    market INT COMMENT '市场/地区: 1~4',
    device VARCHAR(20) COMMENT '设备: mobile/desktop/unknown',
    operative_system VARCHAR(20) COMMENT '操作系统',
    source VARCHAR(20) COMMENT '流量来源: Direct/Seo/Ads/unknown',
    total_pages_visited INT COMMENT '累计访问页面数',
    home_page INT COMMENT '首页访问数',
    listing_page INT COMMENT '列表页访问数',
    product_page INT COMMENT '详情页访问数',
    payment_page INT COMMENT '支付页访问数',
    confirmation_page INT COMMENT '确认页访问数',
    funnel_stage VARCHAR(20) COMMENT '最远漏斗阶段',
    is_converted INT COMMENT '是否转化: 0=否, 1=是',
    age_group VARCHAR(10) COMMENT '年龄分组'
);

-- 3. 导入数据（请将路径替换为你的实际文件路径）
--    先用 Python 运行 04_export_for_mysql.py 生成 CSV
LOAD DATA INFILE 'C:/ProgramData/MySQL/MySQL Server 8.0/Uploads/user_behavior_for_mysql.csv'
INTO TABLE user_behavior
FIELDS TERMINATED BY ','
ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(new_user, age, sex, market, device, operative_system, source,
 total_pages_visited, home_page, listing_page, product_page,
 payment_page, confirmation_page, funnel_stage, is_converted, age_group);

-- 4. 验证导入
SELECT COUNT(*) AS total_rows FROM user_behavior;
SELECT * FROM user_behavior LIMIT 10;

-- 5. 创建索引（加速查询）
CREATE INDEX idx_new_user ON user_behavior(new_user);
CREATE INDEX idx_source ON user_behavior(source);
CREATE INDEX idx_device ON user_behavior(device);
CREATE INDEX idx_sex ON user_behavior(sex);
CREATE INDEX idx_market ON user_behavior(market);
CREATE INDEX idx_is_converted ON user_behavior(is_converted);


