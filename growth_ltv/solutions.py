from __future__ import annotations

from pathlib import Path

import pandas as pd

from .config import SQL_DIR
from .database import read_sql


def score_solutions(db_path: Path, out_path: Path) -> pd.DataFrame:
    query = (SQL_DIR / "08_solution_priority.sql").read_text(encoding="utf-8")
    df = read_sql(db_path, query)
    if df.empty:
        raise ValueError("Solution scoring returned no rows.")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False, encoding="utf-8-sig")
    return df
