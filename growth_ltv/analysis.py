from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .config import SQL_DIR
from .database import read_sql
from .plotting import create_all_figures
from .reporting import write_report, write_result_tables


SQL_FILES = {
    "funnel": "01_benefit_funnel.sql",
    "buyer_profile": "02_buyer_profile.sql",
    "voc": "03_voc_behavior_validation.sql",
    "product_ltv": "04_product_ltv_unit_economics.sql",
    "channel_roi": "05_channel_cac_roas_payback.sql",
    "attribution": "06_attribution_bias.sql",
    "incrementality": "07_incrementality_did.sql",
    "solutions": "08_solution_priority.sql",
}


@dataclass(frozen=True)
class AnalysisResult:
    report_path: Path
    figure_paths: dict[str, Path]
    table_paths: dict[str, Path]
    row_counts: dict[str, int]


def run_analysis(db_path: Path, report_path: Path, figure_dir: Path) -> AnalysisResult:
    results = run_sql_suite(db_path)
    figure_paths = create_all_figures(results, figure_dir)
    table_paths = write_result_tables(results, report_path.parent / "tables")
    write_report(results, figure_paths, report_path)
    return AnalysisResult(
        report_path=report_path,
        figure_paths=figure_paths,
        table_paths=table_paths,
        row_counts={name: len(df) for name, df in results.items()},
    )


def run_sql_suite(db_path: Path) -> dict[str, pd.DataFrame]:
    outputs: dict[str, pd.DataFrame] = {}
    for name, filename in SQL_FILES.items():
        query = (SQL_DIR / filename).read_text(encoding="utf-8")
        df = read_sql(db_path, query)
        if df.empty:
            raise ValueError(f"SQL result is empty: {filename}")
        outputs[name] = df
    return outputs
