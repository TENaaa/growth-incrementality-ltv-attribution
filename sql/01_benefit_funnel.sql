WITH user_flags AS (
    SELECT
        u.user_id,
        MAX(CASE WHEN te.event_name = 'exposure' THEN 1 ELSE 0 END) AS exposed,
        MAX(CASE WHEN te.event_name = 'click' THEN 1 ELSE 0 END) AS clicked,
        MAX(CASE WHEN te.event_name = 'mall_visit' THEN 1 ELSE 0 END) AS mall_visited,
        MAX(CASE WHEN te.event_name = 'product_detail' THEN 1 ELSE 0 END) AS detail_viewed,
        MAX(CASE WHEN te.event_name = 'purchase_intent' THEN 1 ELSE 0 END) AS intented,
        MAX(CASE WHEN te.event_name = 'order_create' THEN 1 ELSE 0 END) AS ordered
    FROM users u
    LEFT JOIN touch_events te ON te.user_id = u.user_id
    GROUP BY u.user_id
),
stages AS (
    SELECT '01_eligible_users' AS stage, COUNT(*) AS users FROM user_flags
    UNION ALL SELECT '02_exposed', SUM(exposed) FROM user_flags
    UNION ALL SELECT '03_clicked', SUM(CASE WHEN exposed = 1 AND clicked = 1 THEN 1 ELSE 0 END) FROM user_flags
    UNION ALL SELECT '04_mall_visit', SUM(CASE WHEN exposed = 1 AND clicked = 1 AND mall_visited = 1 THEN 1 ELSE 0 END) FROM user_flags
    UNION ALL SELECT '05_product_detail', SUM(CASE WHEN exposed = 1 AND clicked = 1 AND mall_visited = 1 AND detail_viewed = 1 THEN 1 ELSE 0 END) FROM user_flags
    UNION ALL SELECT '06_purchase_intent', SUM(CASE WHEN exposed = 1 AND clicked = 1 AND mall_visited = 1 AND detail_viewed = 1 AND intented = 1 THEN 1 ELSE 0 END) FROM user_flags
    UNION ALL SELECT '07_order_created', SUM(CASE WHEN exposed = 1 AND clicked = 1 AND mall_visited = 1 AND detail_viewed = 1 AND intented = 1 AND ordered = 1 THEN 1 ELSE 0 END) FROM user_flags
),
base AS (
    SELECT users AS eligible_users FROM stages WHERE stage = '01_eligible_users'
)
SELECT
    stage,
    users,
    ROUND(1.0 * users / eligible_users, 4) AS rate_of_eligible,
    ROUND(1.0 * users / LAG(users) OVER (ORDER BY stage), 4) AS step_conversion_rate
FROM stages
CROSS JOIN base
ORDER BY stage;
