WITH user_behavior AS (
    SELECT
        u.user_id,
        MAX(CASE WHEN te.event_name = 'exposure' THEN 1 ELSE 0 END) AS exposed,
        MAX(CASE WHEN te.event_name = 'mall_visit' THEN 1 ELSE 0 END) AS mall_visited,
        MAX(CASE WHEN te.event_name = 'product_detail' THEN 1 ELSE 0 END) AS detail_viewed,
        MAX(CASE WHEN re.refunded_flag = 0 THEN 1 ELSE 0 END) AS purchased
    FROM users u
    LEFT JOIN touch_events te ON te.user_id = u.user_id
    LEFT JOIN revenue_events re ON re.user_id = u.user_id
    GROUP BY u.user_id
)
SELECT
    sf.feedback_category,
    sf.feedback_tag,
    COUNT(*) AS mentions,
    ROUND(AVG(sf.severity_score), 2) AS avg_severity,
    ROUND(1.0 * SUM(CASE WHEN ub.exposed = 0 THEN 1 ELSE 0 END) / COUNT(*), 4) AS no_exposure_share,
    ROUND(1.0 * SUM(CASE WHEN ub.mall_visited = 0 THEN 1 ELSE 0 END) / COUNT(*), 4) AS no_mall_visit_share,
    ROUND(1.0 * SUM(CASE WHEN ub.purchased = 1 THEN 1 ELSE 0 END) / COUNT(*), 4) AS buyer_rate
FROM survey_feedback sf
JOIN user_behavior ub ON ub.user_id = sf.user_id
GROUP BY sf.feedback_category, sf.feedback_tag
ORDER BY mentions DESC, avg_severity DESC;
