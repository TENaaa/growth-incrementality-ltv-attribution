from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


TABLES = [
    "users",
    "benefit_products",
    "placements",
    "campaigns",
    "daily_spend_inventory",
    "touch_events",
    "revenue_events",
    "survey_feedback",
    "experiment_cells",
    "solution_scores",
]


def build_database(csv_dir: Path, db_path: Path) -> dict[str, int]:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    row_counts: dict[str, int] = {}
    with sqlite3.connect(db_path) as conn:
        for table in TABLES:
            csv_path = csv_dir / f"{table}.csv"
            if not csv_path.exists():
                raise FileNotFoundError(f"Missing required CSV: {csv_path}")
            df = pd.read_csv(csv_path)
            df.to_sql(table, conn, index=False, if_exists="replace")
            row_counts[table] = len(df)

        conn.executescript(
            """
            CREATE INDEX idx_touch_user_date ON touch_events(user_id, event_date);
            CREATE INDEX idx_touch_event_name ON touch_events(event_name);
            CREATE INDEX idx_touch_campaign ON touch_events(campaign_id);
            CREATE INDEX idx_revenue_user_date ON revenue_events(user_id, event_date);
            CREATE INDEX idx_revenue_touch ON revenue_events(attributed_touch_event_id);
            CREATE INDEX idx_experiment_user ON experiment_cells(user_id);
            CREATE INDEX idx_feedback_user ON survey_feedback(user_id);
            """
        )

    return row_counts


def read_sql(db_path: Path, sql: str) -> pd.DataFrame:
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn)
