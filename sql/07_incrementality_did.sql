WITH user_post AS (
    SELECT
        u.user_id,
        ec.variant,
        u.pre_period_ltv,
        COALESCE(SUM(CASE WHEN re.refunded_flag = 0 THEN re.gross_margin ELSE 0 END), 0) AS post_period_ltv,
        MAX(CASE WHEN re.refunded_flag = 0 THEN 1 ELSE 0 END) AS purchased
    FROM users u
    JOIN experiment_cells ec ON ec.user_id = u.user_id
    LEFT JOIN revenue_events re ON re.user_id = u.user_id
    GROUP BY u.user_id, ec.variant, u.pre_period_ltv
),
variant_summary AS (
    SELECT
        variant,
        COUNT(*) AS users,
        ROUND(AVG(pre_period_ltv), 2) AS avg_pre_ltv,
        ROUND(AVG(post_period_ltv), 2) AS avg_post_ltv,
        ROUND(AVG(post_period_ltv - pre_period_ltv), 2) AS avg_delta_ltv,
        SUM(purchased) AS buyers,
        ROUND(1.0 * SUM(purchased) / COUNT(*), 4) AS buyer_rate
    FROM user_post
    GROUP BY variant
),
baseline AS (
    SELECT
        MAX(CASE WHEN variant = 'holdout' THEN avg_delta_ltv END) AS holdout_delta,
        MAX(CASE WHEN variant = 'control' THEN avg_delta_ltv END) AS control_delta,
        MAX(CASE WHEN variant = 'holdout' THEN buyer_rate END) AS holdout_buyer_rate,
        MAX(CASE WHEN variant = 'control' THEN buyer_rate END) AS control_buyer_rate
    FROM variant_summary
)
SELECT
    vs.variant,
    vs.users,
    vs.avg_pre_ltv,
    vs.avg_post_ltv,
    vs.avg_delta_ltv,
    vs.buyers,
    vs.buyer_rate,
    ROUND(vs.avg_delta_ltv - b.holdout_delta, 2) AS incremental_ltv_vs_holdout,
    ROUND(vs.avg_delta_ltv - b.control_delta, 2) AS did_ltv_vs_control,
    ROUND(vs.buyer_rate - b.holdout_buyer_rate, 4) AS incremental_buyer_rate_vs_holdout,
    ROUND(vs.buyer_rate - b.control_buyer_rate, 4) AS did_buyer_rate_vs_control
FROM variant_summary vs
CROSS JOIN baseline b
ORDER BY
    CASE vs.variant
        WHEN 'holdout' THEN 1
        WHEN 'control' THEN 2
        WHEN 'treatment' THEN 3
        ELSE 4
    END;
