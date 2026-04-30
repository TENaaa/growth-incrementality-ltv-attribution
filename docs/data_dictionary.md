# 数据字典

本项目所有数据均为合成数据，只用于展示分析方法和项目结构。

## users

| 字段 | 说明 |
| --- | --- |
| user_id | 虚拟用户 ID |
| register_date | 注册日期 |
| city_tier | 城市层级，T1/T2/T3/T4 |
| model_segment | 抽象车型段 |
| vehicle_age_bucket | 车龄分层 |
| lifecycle_stage | 生命周期阶段 |
| app_active_level | App 活跃等级 |
| service_preference | 用车服务偏好 |
| store_distance_bucket | 服务网点距离分层 |
| monthly_app_sessions | 月均 App 会话数 |
| service_visits_12m | 近 12 月服务行为次数 |
| pre_period_ltv | 实验前权益相关 LTV |
| benefit_affinity_score | 权益偏好分 |

## benefit_products

| 字段 | 说明 |
| --- | --- |
| product_id | 虚拟产品 ID |
| product_category | 产品类别 |
| product_name | 产品包名称 |
| package_tier | 产品版本 |
| list_price | 标价 |
| unit_cost | 单包履约成本 |
| service_units | 服务次数 |
| service_coverage_level | 服务覆盖等级 |
| is_bundle | 是否组合包 |

## placements

| 字段 | 说明 |
| --- | --- |
| placement_id | 虚拟触点 ID |
| placement_type | 触点类型 |
| placement_name | 触点名称 |
| channel_family | 渠道大类 |
| cost_model | 成本模型 |

## campaigns

| 字段 | 说明 |
| --- | --- |
| campaign_id | 虚拟活动 ID |
| campaign_name | 活动名称 |
| target_segment | 目标人群 |
| primary_product_id | 主推产品 |
| primary_placement_id | 主触点 |
| start_date | 活动开始日期 |
| end_date | 活动结束日期 |
| budget | 模拟预算 |
| promo_strategy | 促销策略 |

## touch_events

| 字段 | 说明 |
| --- | --- |
| touch_event_id | 虚拟触点事件 ID |
| user_id | 虚拟用户 ID |
| event_date | 事件日期 |
| campaign_id | 活动 ID |
| placement_id | 触点 ID |
| product_id | 产品 ID |
| event_name | exposure/click/mall_visit/product_detail/purchase_intent/order_create |
| touch_rank | 用户路径中的触点顺序 |
| event_cost | 触点成本 |

## revenue_events

| 字段 | 说明 |
| --- | --- |
| revenue_event_id | 虚拟收入事件 ID |
| order_id | 虚拟订单 ID |
| user_id | 虚拟用户 ID |
| product_id | 产品 ID |
| campaign_id | 活动 ID |
| attributed_touch_event_id | 订单关联的触点事件 ID |
| event_date | 订单日期 |
| gross_revenue | 订单收入 |
| service_cost | 服务成本 |
| gross_margin | 毛利 |
| redeemed_flag | 是否核销 |
| refunded_flag | 是否退款 |
| repeat_purchase_flag | 是否复购 |

## survey_feedback

| 字段 | 说明 |
| --- | --- |
| feedback_id | 虚拟反馈 ID |
| user_id | 虚拟用户 ID |
| feedback_tag | VOC 标签 |
| feedback_category | VOC 类别 |
| feedback_text | 合成反馈描述 |
| severity_score | 严重度评分 |
| mentioned_flag | 是否提及 |

## experiment_cells

| 字段 | 说明 |
| --- | --- |
| cell_id | 实验 cell |
| user_id | 虚拟用户 ID |
| city_tier | 城市层级 |
| vehicle_age_bucket | 车龄分层 |
| app_active_level | App 活跃等级 |
| variant | holdout/control/treatment |
| assigned_at | 分组日期 |

## daily_spend_inventory

| 字段 | 说明 |
| --- | --- |
| event_date | 日期 |
| campaign_id | 活动 ID |
| campaign_name | 活动名称 |
| placement_id | 触点 ID |
| placement_name | 触点名称 |
| channel_family | 渠道大类 |
| inventory | 模拟库存 |
| exposures | 曝光数 |
| clicks | 点击数 |
| spend | 成本 |
| cpm | 千次曝光成本 |
| cpc | 点击成本 |

## solution_scores

| 字段 | 说明 |
| --- | --- |
| solution_id | 方案 ID |
| root_cause | 对应根因 |
| solution_name | 方案名称 |
| benefit_score | 收益评分 |
| difficulty_score | 难度评分 |
| budget_score | 预算评分 |
| risk_score | 风险评分 |
| expected_lift_pp | 预期增量百分点 |
| priority_score | 综合分 |
| priority | P0/P1/P2 |
