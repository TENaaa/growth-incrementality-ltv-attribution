from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = PROJECT_ROOT / "sql"
DEFAULT_CSV_DIR = PROJECT_ROOT / "data" / "synthetic"
DEFAULT_DB_PATH = PROJECT_ROOT / "output" / "analytics.sqlite"
DEFAULT_REPORT_PATH = PROJECT_ROOT / "reports" / "benefit_growth_ltv_case.md"
DEFAULT_FIGURE_DIR = PROJECT_ROOT / "reports" / "figures"
DEFAULT_SOLUTION_PATH = PROJECT_ROOT / "output" / "solution_priority.csv"
