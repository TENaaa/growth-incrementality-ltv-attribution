from __future__ import annotations

import sqlite3
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from growth_ltv.analysis import SQL_FILES, run_analysis  # noqa: E402
from growth_ltv.config import SQL_DIR  # noqa: E402
from growth_ltv.data_generation import generate_synthetic_data  # noqa: E402
from growth_ltv.database import build_database  # noqa: E402
from growth_ltv.solutions import score_solutions  # noqa: E402


def main() -> None:
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        csv_dir = root / "data"
        db_path = root / "analytics.sqlite"
        report_path = root / "reports" / "benefit_growth_ltv_case.md"
        figure_dir = root / "reports" / "figures"
        solution_path = root / "output" / "solution_priority.csv"

        generated = generate_synthetic_data(csv_dir, n_users=1200, seed=2026)
        assert generated.row_counts["users"] == 1200
        assert generated.row_counts["touch_events"] > 0
        assert generated.row_counts["revenue_events"] > 0

        _assert_privacy(csv_dir)
        _assert_join_integrity(csv_dir)
        _assert_business_ranges(csv_dir)

        db_counts = build_database(csv_dir, db_path)
        assert db_counts["users"] == 1200
        _assert_sql_outputs(db_path)

        analysis = run_analysis(db_path, report_path, figure_dir)
        assert analysis.report_path.exists()
        assert len(list(figure_dir.glob("*.png"))) == 8
        assert "车主 App 用车权益增长" in report_path.read_text(encoding="utf-8")

        solutions = score_solutions(db_path, solution_path)
        assert solution_path.exists()
        assert {"P0", "P1"}.issubset(set(solutions["priority"]))

        print("smoke_test passed")


def _assert_join_integrity(csv_dir: Path) -> None:
    users = pd.read_csv(csv_dir / "users.csv")
    touch = pd.read_csv(csv_dir / "touch_events.csv")
    revenue = pd.read_csv(csv_dir / "revenue_events.csv")
    products = pd.read_csv(csv_dir / "benefit_products.csv")
    campaigns = pd.read_csv(csv_dir / "campaigns.csv")
    experiment = pd.read_csv(csv_dir / "experiment_cells.csv")

    user_ids = set(users["user_id"])
    assert set(touch["user_id"]).issubset(user_ids)
    assert set(revenue["user_id"]).issubset(user_ids)
    assert set(experiment["user_id"]) == user_ids
    assert set(touch["product_id"]).issubset(set(products["product_id"]))
    assert set(revenue["product_id"]).issubset(set(products["product_id"]))
    assert set(touch["campaign_id"]).issubset(set(campaigns["campaign_id"]))

    touch_ids = set(touch["touch_event_id"])
    assert set(revenue["attributed_touch_event_id"]).issubset(touch_ids)

    touch_dates = touch.merge(users[["user_id", "register_date"]], on="user_id")
    assert (pd.to_datetime(touch_dates["event_date"]) >= pd.to_datetime(touch_dates["register_date"])).all()
    revenue_dates = revenue.merge(touch[["touch_event_id", "event_date"]], left_on="attributed_touch_event_id", right_on="touch_event_id")
    assert (pd.to_datetime(revenue_dates["event_date_x"]) >= pd.to_datetime(revenue_dates["event_date_y"])).all()


def _assert_business_ranges(csv_dir: Path) -> None:
    touch = pd.read_csv(csv_dir / "touch_events.csv")
    revenue = pd.read_csv(csv_dir / "revenue_events.csv")
    experiment = pd.read_csv(csv_dir / "experiment_cells.csv")

    users_by_stage = {stage: touch.loc[touch["event_name"] == stage, "user_id"].nunique() for stage in ["exposure", "click", "mall_visit", "product_detail", "purchase_intent", "order_create"]}
    stage_values = list(users_by_stage.values())
    assert stage_values == sorted(stage_values, reverse=True), users_by_stage

    assert (revenue[["gross_revenue", "service_cost", "gross_margin"]] >= 0).all().all()
    assert revenue["refunded_flag"].mean() < 0.18
    assert revenue["redeemed_flag"].mean() > 0.45

    shares = experiment["variant"].value_counts(normalize=True)
    assert 0.10 <= shares["holdout"] <= 0.20
    assert 0.35 <= shares["control"] <= 0.50
    assert 0.35 <= shares["treatment"] <= 0.50


def _assert_sql_outputs(db_path: Path) -> None:
    with sqlite3.connect(db_path) as conn:
        for filename in SQL_FILES.values():
            sql = (SQL_DIR / filename).read_text(encoding="utf-8")
            df = pd.read_sql_query(sql, conn)
            assert not df.empty, filename

        product_ltv = pd.read_sql_query((SQL_DIR / "04_product_ltv_unit_economics.sql").read_text(encoding="utf-8"), conn)
        assert (product_ltv["ltv_7d"] <= product_ltv["ltv_30d"]).all()
        assert (product_ltv["ltv_30d"] <= product_ltv["ltv_90d"]).all()

        attribution = pd.read_sql_query((SQL_DIR / "06_attribution_bias.sql").read_text(encoding="utf-8"), conn)
        totals = attribution.groupby("attribution_model")["attributed_revenue"].sum()
        assert totals.max() / totals.min() < 1.01


def _assert_privacy(csv_dir: Path) -> None:
    forbidden_terms = [
        "安" + "吉" + "星",
        "上" + "汽",
        "BD" + "CO",
        "On" + "Star",
        "O" + "PEX",
        "V" + "IN",
        "手机" + "号",
        "真实" + "财务" + "目标",
        "真实" + "问卷" + "数字",
    ]
    forbidden_columns = {"vin", "phone", "mobile", "id_card", "license_plate", "real_name"}
    for csv_path in csv_dir.glob("*.csv"):
        text = csv_path.read_text(encoding="utf-8")
        for term in forbidden_terms:
            assert term not in text, f"{term} found in {csv_path}"
        columns = set(pd.read_csv(csv_path, nrows=0).columns.str.lower())
        assert forbidden_columns.isdisjoint(columns), f"privacy-sensitive column in {csv_path}"


if __name__ == "__main__":
    main()
