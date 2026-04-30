SELECT
    solution_id,
    root_cause,
    solution_name,
    benefit_score,
    difficulty_score,
    budget_score,
    risk_score,
    expected_lift_pp,
    priority_score,
    priority,
    RANK() OVER (
        ORDER BY
            CASE priority WHEN 'P0' THEN 1 WHEN 'P1' THEN 2 ELSE 3 END,
            priority_score DESC
    ) AS solution_rank
FROM solution_scores
ORDER BY solution_rank;
