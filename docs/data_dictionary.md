# 数据字典

## 数据集：用户行为分析

字段清单：

- new_user (int): 新用户标识，0=老用户, 1=新用户
- age (int): 用户年龄，范围 17~123
- sex (str): 用户性别，Male, Female, (0=未知)
- market (int): 所属市场/地区，1~4
- device (str): 访问设备类型，mobile, desktop, (0=未知)
- operative_system (str): 操作系统，windows, iOS, android, mac, linux, other, (0=未知)
- source (str): 流量来源渠道，Direct, Seo, Ads, (0=未知)
- total_pages_visited (int): 累计访问页面总数，1~28
- home_page (int): 首页访问次数，恒为1
- listing_page (int): 列表页访问次数，0~1
- product_page (int): 商品详情页访问次数，0~1
- payment_page (int): 支付页访问次数，0~1
- confirmation_page (int): 订单确认页访问次数，0~1

## 说明

- 每条记录代表一个用户的单次会话（Session）
- home_page 恒为 1，表示会话必然从首页开始
- listing_page / product_page / payment_page / confirmation_page 为 1 表示该页面被访问过，0 表示未到达
- 通过这4个页面字段可以构建用户转化漏斗：首页 > 列表页 > 详情页 > 支付页 > 确认页
- total_pages_visited 反映了用户浏览深度
