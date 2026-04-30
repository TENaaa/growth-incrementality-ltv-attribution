WITH path_events AS (
    SELECT
        re.order_id,
        re.user_id,
        re.gross_revenue,
        p.placement_name,
        te.event_date,
        julianday(re.event_date) - julianday(te.event_date) AS days_before_order,
        ROW_NUMBER() OVER (PARTITION BY re.order_id ORDER BY te.event_date, te.touch_event_id) AS rn_first,
        ROW_NUMBER() OVER (PARTITION BY re.order_id ORDER BY te.event_date DESC, te.touch_event_id DESC) AS rn_last,
        COUNT(*) OVER (PARTITION BY re.order_id) AS touch_count,
        1.0 / (1.0 + julianday(re.event_date) - julianday(te.event_date)) AS decay_weight
    FROM revenue_events re
    JOIN touch_events te
      ON te.user_id = re.user_id
     AND te.event_name IN ('exposure', 'click', 'mall_visit', 'product_detail', 'purchase_intent')
     AND julianday(te.event_date) <= julianday(re.event_date)
    JOIN placements p ON p.placement_id = te.placement_id
    WHERE re.refunded_flag = 0
),
weighted AS (
    SELECT
        *,
        SUM(decay_weight) OVER (PARTITION BY order_id) AS total_decay_weight
    FROM path_events
),
credits AS (
    SELECT 'first_touch' AS attribution_model, placement_name, order_id,
           CASE WHEN rn_first = 1 THEN gross_revenue ELSE 0 END AS revenue_credit
    FROM weighted
    UNION ALL
    SELECT 'last_touch', placement_name, order_id,
           CASE WHEN rn_last = 1 THEN gross_revenue ELSE 0 END
    FROM weighted
    UNION ALL
    SELECT 'linear', placement_name, order_id,
           gross_revenue / touch_count
    FROM weighted
    UNION ALL
    SELECT 'time_decay', placement_name, order_id,
           gross_revenue * decay_weight / total_decay_weight
    FROM weighted
)
SELECT
    attribution_model,
    placement_name,
    ROUND(SUM(revenue_credit), 2) AS attributed_revenue,
    ROUND(SUM(revenue_credit) / NULLIF(SUM(SUM(revenue_credit)) OVER (PARTITION BY attribution_model), 0), 4) AS revenue_share
FROM credits
GROUP BY attribution_model, placement_name
HAVING attributed_revenue > 0
ORDER BY attribution_model, attributed_revenue DESC;
