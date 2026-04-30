SELECT
    bp.product_category,
    bp.product_name,
    bp.package_tier,
    COUNT(DISTINCT re.order_id) AS orders,
    COUNT(DISTINCT re.user_id) AS buyers,
    ROUND(SUM(re.gross_revenue), 2) AS gross_revenue,
    ROUND(SUM(re.service_cost), 2) AS service_cost,
    ROUND(SUM(re.gross_margin), 2) AS gross_margin,
    ROUND(1.0 * SUM(re.gross_margin) / NULLIF(SUM(re.gross_revenue), 0), 4) AS margin_rate,
    ROUND(1.0 * SUM(re.redeemed_flag) / NULLIF(COUNT(*), 0), 4) AS redemption_rate,
    ROUND(1.0 * SUM(re.refunded_flag) / NULLIF(COUNT(*), 0), 4) AS refund_rate,
    ROUND(1.0 * SUM(re.repeat_purchase_flag) / NULLIF(COUNT(*), 0), 4) AS repeat_purchase_rate,
    ROUND(SUM(CASE WHEN julianday(re.event_date) - julianday(u.register_date) <= 7 THEN re.gross_margin ELSE 0 END), 2) AS ltv_7d,
    ROUND(SUM(CASE WHEN julianday(re.event_date) - julianday(u.register_date) <= 30 THEN re.gross_margin ELSE 0 END), 2) AS ltv_30d,
    ROUND(SUM(CASE WHEN julianday(re.event_date) - julianday(u.register_date) <= 90 THEN re.gross_margin ELSE 0 END), 2) AS ltv_90d
FROM revenue_events re
JOIN benefit_products bp ON bp.product_id = re.product_id
JOIN users u ON u.user_id = re.user_id
WHERE re.refunded_flag = 0
GROUP BY bp.product_category, bp.product_name, bp.package_tier
ORDER BY gross_margin DESC;
