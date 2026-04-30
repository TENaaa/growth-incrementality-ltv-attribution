WITH spend AS (
    SELECT
        placement_id,
        SUM(spend) AS spend,
        SUM(exposures) AS exposures,
        SUM(clicks) AS clicks
    FROM daily_spend_inventory
    GROUP BY placement_id
),
attributed_revenue AS (
    SELECT
        te.placement_id,
        COUNT(DISTINCT re.user_id) AS buyers,
        COUNT(DISTINCT re.order_id) AS orders,
        SUM(CASE WHEN re.refunded_flag = 0 THEN re.gross_revenue ELSE 0 END) AS gross_revenue,
        SUM(CASE WHEN re.refunded_flag = 0 THEN re.gross_margin ELSE 0 END) AS gross_margin,
        MIN(CASE WHEN re.refunded_flag = 0 THEN julianday(re.event_date) - julianday(u.register_date) END) AS first_payback_day
    FROM revenue_events re
    JOIN touch_events te ON te.touch_event_id = re.attributed_touch_event_id
    JOIN users u ON u.user_id = re.user_id
    GROUP BY te.placement_id
)
SELECT
    p.placement_type,
    p.placement_name,
    p.channel_family,
    ROUND(COALESCE(s.spend, 0), 2) AS spend,
    COALESCE(s.exposures, 0) AS exposures,
    COALESCE(s.clicks, 0) AS clicks,
    COALESCE(ar.buyers, 0) AS buyers,
    COALESCE(ar.orders, 0) AS orders,
    ROUND(COALESCE(ar.gross_revenue, 0), 2) AS gross_revenue,
    ROUND(COALESCE(ar.gross_margin, 0), 2) AS gross_margin,
    ROUND(COALESCE(s.spend, 0) / NULLIF(ar.buyers, 0), 2) AS cac,
    ROUND(COALESCE(s.spend, 0) / NULLIF(ar.orders, 0), 2) AS cpa,
    ROUND(COALESCE(ar.gross_revenue, 0) / NULLIF(s.spend, 0), 2) AS roas,
    ROUND(COALESCE(ar.gross_margin, 0) / NULLIF(s.spend, 0), 2) AS margin_roas,
    ROUND(ar.first_payback_day, 1) AS payback_day
FROM placements p
LEFT JOIN spend s ON s.placement_id = p.placement_id
LEFT JOIN attributed_revenue ar ON ar.placement_id = p.placement_id
ORDER BY margin_roas DESC;
