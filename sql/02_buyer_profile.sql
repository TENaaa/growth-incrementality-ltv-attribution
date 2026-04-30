WITH buyer_flags AS (
    SELECT
        u.user_id,
        u.city_tier,
        u.model_segment,
        u.vehicle_age_bucket,
        u.lifecycle_stage,
        u.app_active_level,
        u.service_preference,
        u.store_distance_bucket,
        CASE WHEN COUNT(re.order_id) > 0 THEN 1 ELSE 0 END AS is_buyer
    FROM users u
    LEFT JOIN revenue_events re
      ON re.user_id = u.user_id
     AND re.refunded_flag = 0
    GROUP BY u.user_id
),
overall AS (
    SELECT 1.0 * SUM(is_buyer) / COUNT(*) AS overall_buyer_rate
    FROM buyer_flags
),
segments AS (
    SELECT 'city_tier' AS dimension, city_tier AS segment_value, COUNT(*) AS users, SUM(is_buyer) AS buyers
    FROM buyer_flags GROUP BY city_tier
    UNION ALL
    SELECT 'model_segment', model_segment, COUNT(*), SUM(is_buyer)
    FROM buyer_flags GROUP BY model_segment
    UNION ALL
    SELECT 'vehicle_age_bucket', vehicle_age_bucket, COUNT(*), SUM(is_buyer)
    FROM buyer_flags GROUP BY vehicle_age_bucket
    UNION ALL
    SELECT 'lifecycle_stage', lifecycle_stage, COUNT(*), SUM(is_buyer)
    FROM buyer_flags GROUP BY lifecycle_stage
    UNION ALL
    SELECT 'app_active_level', app_active_level, COUNT(*), SUM(is_buyer)
    FROM buyer_flags GROUP BY app_active_level
    UNION ALL
    SELECT 'service_preference', service_preference, COUNT(*), SUM(is_buyer)
    FROM buyer_flags GROUP BY service_preference
    UNION ALL
    SELECT 'store_distance_bucket', store_distance_bucket, COUNT(*), SUM(is_buyer)
    FROM buyer_flags GROUP BY store_distance_bucket
)
SELECT
    dimension,
    segment_value,
    users,
    buyers,
    ROUND(1.0 * buyers / users, 4) AS buyer_rate,
    ROUND((1.0 * buyers / users) / overall_buyer_rate, 2) AS index_vs_average
FROM segments
CROSS JOIN overall
WHERE users >= 80
ORDER BY index_vs_average DESC, users DESC;
