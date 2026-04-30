from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class DataGenerationResult:
    output_dir: Path
    row_counts: dict[str, int]


PRODUCTS = [
    ("P001", "car_wash", "基础洗车包", "basic", 99.0, 55.0, 3, "high", False),
    ("P002", "car_wash", "标准洗车包", "standard", 199.0, 118.0, 8, "medium", False),
    ("P003", "chauffeur", "基础代驾包", "basic", 159.0, 95.0, 2, "medium", False),
    ("P004", "chauffeur", "通勤代驾包", "standard", 299.0, 172.0, 4, "low", False),
    ("P005", "tire_repair", "应急补胎权益", "standard", 199.0, 78.0, 1, "medium", False),
    ("P006", "maintenance", "保养抵扣权益", "standard", 299.0, 188.0, 1, "high", False),
    ("P007", "travel_care", "安心出行权益", "premium", 399.0, 214.0, 4, "medium", True),
    ("P008", "combo", "用车权益组合包", "bundle", 499.0, 262.0, 12, "medium", True),
]

PLACEMENTS = [
    ("PL01", "my_car_tab", "爱车板块入口", "owned_app", "inventory"),
    ("PL02", "benefit_mall_entry", "用车权益商城入口", "owned_app", "inventory"),
    ("PL03", "home_banner", "首页Banner", "owned_app", "inventory"),
    ("PL04", "push", "App Push", "message", "cpc"),
    ("PL05", "sms", "短信提醒", "message", "cpc"),
    ("PL06", "content_post", "内容推文", "content", "cpm"),
    ("PL07", "campaign_landing", "活动承接页", "owned_app", "inventory"),
    ("PL08", "external_search", "外部搜索广告", "paid_media", "cpc"),
]

CAMPAIGNS = [
    ("CA01", "商城入口强化", "all_owners", "P008", "PL02", "2025-01-01", "2025-06-30", 78000.0, "入口强化"),
    ("CA02", "洗车权益试用", "high_app_city", "P001", "PL03", "2025-01-15", "2025-06-30", 65000.0, "低价试用"),
    ("CA03", "通勤代驾场景", "t1_t2_commute", "P003", "PL04", "2025-02-01", "2025-06-30", 72000.0, "场景化触达"),
    ("CA04", "补胎安全提醒", "service_due", "P005", "PL05", "2025-02-15", "2025-06-30", 56000.0, "安全场景"),
    ("CA05", "组合包升级", "high_value", "P008", "PL07", "2025-03-01", "2025-06-30", 84000.0, "组合优惠"),
    ("CA06", "沉默用户唤醒", "dormant", "P007", "PL04", "2025-03-15", "2025-06-30", 42000.0, "唤醒券"),
    ("CA07", "权益内容教育", "low_awareness", "P002", "PL06", "2025-01-01", "2025-06-30", 36000.0, "内容种草"),
    ("CA08", "城市覆盖测试", "distance_sensitive", "P001", "PL08", "2025-04-01", "2025-06-30", 48000.0, "城市测试"),
]

PLACEMENT_COST = {
    "PL01": 0.02,
    "PL02": 0.03,
    "PL03": 0.05,
    "PL04": 0.10,
    "PL05": 0.22,
    "PL06": 0.04,
    "PL07": 0.06,
    "PL08": 1.20,
}

VOC_TAGS = [
    ("low_awareness", "触达不足", "没有看到权益产品入口或介绍"),
    ("weak_entry", "入口弱", "找不到商城入口或入口不明显"),
    ("no_current_need", "需求弱", "当前没有洗车/代驾/补胎需求"),
    ("store_far", "服务覆盖", "可用门店或服务范围不方便"),
    ("too_many_units", "产品设计", "服务次数太多，用不完"),
    ("price_sensitive", "价格", "价格偏高或性价比不清楚"),
    ("service_quality_concern", "服务质量", "担心服务体验和售后保障"),
    ("prefers_competitor", "竞品习惯", "已有习惯使用的同类服务"),
]


def generate_synthetic_data(output_dir: Path, n_users: int = 5000, seed: int = 42) -> DataGenerationResult:
    rng = np.random.default_rng(seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    for stale_csv in output_dir.glob("*.csv"):
        stale_csv.unlink()

    users = _generate_users(rng, n_users)
    benefit_products = pd.DataFrame(
        PRODUCTS,
        columns=[
            "product_id",
            "product_category",
            "product_name",
            "package_tier",
            "list_price",
            "unit_cost",
            "service_units",
            "service_coverage_level",
            "is_bundle",
        ],
    )
    placements = pd.DataFrame(
        PLACEMENTS,
        columns=["placement_id", "placement_type", "placement_name", "channel_family", "cost_model"],
    )
    campaigns = pd.DataFrame(
        CAMPAIGNS,
        columns=[
            "campaign_id",
            "campaign_name",
            "target_segment",
            "primary_product_id",
            "primary_placement_id",
            "start_date",
            "end_date",
            "budget",
            "promo_strategy",
        ],
    )
    experiment_cells = _assign_experiment_cells(users, rng)
    touch_events, revenue_events = _generate_events_and_revenue(users, campaigns, benefit_products, experiment_cells, rng)
    survey_feedback = _generate_survey_feedback(users, touch_events, revenue_events, rng)
    daily_spend_inventory = _build_daily_spend_inventory(touch_events, campaigns, placements)
    solution_scores = _solution_scores()

    tables = {
        "users": users,
        "benefit_products": benefit_products,
        "placements": placements,
        "campaigns": campaigns,
        "daily_spend_inventory": daily_spend_inventory,
        "touch_events": touch_events,
        "revenue_events": revenue_events,
        "survey_feedback": survey_feedback,
        "experiment_cells": experiment_cells,
        "solution_scores": solution_scores,
    }
    for name, table in tables.items():
        table.to_csv(output_dir / f"{name}.csv", index=False)

    return DataGenerationResult(output_dir=output_dir, row_counts={name: len(table) for name, table in tables.items()})


def _generate_users(rng: np.random.Generator, n_users: int) -> pd.DataFrame:
    user_ids = np.array([f"U{i:06d}" for i in range(1, n_users + 1)])
    register_dates = pd.Timestamp("2025-01-01") + pd.to_timedelta(rng.integers(0, 151, size=n_users), unit="D")
    city_tier = _choice(rng, ["T1", "T2", "T3", "T4"], n_users, [0.18, 0.34, 0.31, 0.17])
    model_segment = _choice(rng, ["compact_suv", "family_sedan", "city_ev", "premium_mpv", "pickup"], n_users, [0.27, 0.28, 0.21, 0.14, 0.10])
    vehicle_age_bucket = _choice(rng, ["0-1y", "1-3y", "3y+"], n_users, [0.32, 0.45, 0.23])
    lifecycle_stage = _choice(rng, ["new_owner", "active_owner", "service_due", "dormant"], n_users, [0.25, 0.36, 0.24, 0.15])
    app_active_level = _choice(rng, ["low", "mid", "high"], n_users, [0.32, 0.43, 0.25])
    service_preference = _choice(
        rng,
        ["car_wash", "chauffeur", "tire_repair", "maintenance", "travel_care", "combo"],
        n_users,
        [0.24, 0.15, 0.16, 0.20, 0.12, 0.13],
    )
    store_distance_bucket = _choice(rng, ["near", "medium", "far"], n_users, [0.45, 0.37, 0.18])
    monthly_app_sessions = rng.poisson(np.select([app_active_level == "low", app_active_level == "mid"], [2.0, 6.0], default=13.0)).clip(0, 45)
    service_visits_12m = rng.poisson(np.select([lifecycle_stage == "service_due", lifecycle_stage == "active_owner"], [2.0, 1.4], default=0.8)).clip(0, 8)
    pre_period_ltv = np.round(
        rng.gamma(shape=2.1, scale=18.0, size=n_users)
        + 18 * (app_active_level == "high")
        + 12 * (store_distance_bucket == "near")
        - 8 * (lifecycle_stage == "dormant"),
        2,
    ).clip(0, None)
    benefit_affinity_score = np.clip(
        0.28
        + 0.12 * (app_active_level == "high")
        + 0.07 * (vehicle_age_bucket == "0-1y")
        + 0.08 * (store_distance_bucket == "near")
        + 0.04 * (city_tier == "T1")
        + 0.03 * service_visits_12m
        + rng.normal(0, 0.10, n_users),
        0.02,
        0.95,
    )
    return pd.DataFrame(
        {
            "user_id": user_ids,
            "register_date": register_dates.strftime("%Y-%m-%d"),
            "city_tier": city_tier,
            "model_segment": model_segment,
            "vehicle_age_bucket": vehicle_age_bucket,
            "lifecycle_stage": lifecycle_stage,
            "app_active_level": app_active_level,
            "service_preference": service_preference,
            "store_distance_bucket": store_distance_bucket,
            "monthly_app_sessions": monthly_app_sessions.astype(int),
            "service_visits_12m": service_visits_12m.astype(int),
            "pre_period_ltv": pre_period_ltv,
            "benefit_affinity_score": benefit_affinity_score.round(4),
        }
    )


def _assign_experiment_cells(users: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    variants = rng.choice(["holdout", "control", "treatment"], size=len(users), p=[0.15, 0.425, 0.425])
    cells = users[["user_id", "city_tier", "vehicle_age_bucket", "app_active_level"]].copy()
    cells["variant"] = variants
    cells["cell_id"] = (
        cells["city_tier"] + "_" + cells["vehicle_age_bucket"].str.replace("+", "plus", regex=False) + "_" + cells["app_active_level"] + "_" + cells["variant"]
    )
    cells["assigned_at"] = pd.to_datetime(users["register_date"]) + pd.to_timedelta(rng.integers(0, 7, size=len(users)), unit="D")
    cells["assigned_at"] = cells["assigned_at"].dt.strftime("%Y-%m-%d")
    return cells[["cell_id", "user_id", "city_tier", "vehicle_age_bucket", "app_active_level", "variant", "assigned_at"]]


def _generate_events_and_revenue(
    users: pd.DataFrame,
    campaigns: pd.DataFrame,
    products: pd.DataFrame,
    experiment_cells: pd.DataFrame,
    rng: np.random.Generator,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    campaign_lookup = campaigns.set_index("campaign_id").to_dict("index")
    product_lookup = products.set_index("product_id").to_dict("index")
    user_frame = users.merge(experiment_cells[["user_id", "variant", "assigned_at"]], on="user_id")

    touch_events: list[dict[str, object]] = []
    revenue_events: list[dict[str, object]] = []

    for row in user_frame.itertuples(index=False):
        campaign_id = _select_campaign(row, rng)
        campaign = campaign_lookup[campaign_id]
        product_id = _select_product(row, campaign["primary_product_id"], rng)
        product = product_lookup[product_id]
        placements = _placement_sequence(row.variant, campaign["primary_placement_id"], rng)
        base_date = pd.Timestamp(row.assigned_at)
        propensity = _purchase_propensity(row, product, row.variant)
        order_created = False
        last_touch_event_id: str | None = None

        for rank, placement_id in enumerate(placements, start=1):
            event_date = base_date + pd.to_timedelta(int(rng.integers(0, 18)), unit="D")
            exposure_event_id = f"TE{len(touch_events) + 1:08d}"
            exposure_prob = 0.95 if row.variant != "holdout" else 0.45
            if rng.random() > exposure_prob:
                continue
            touch_events.append(
                _touch_event(
                    exposure_event_id,
                    row.user_id,
                    event_date,
                    campaign_id,
                    placement_id,
                    product_id,
                    "exposure",
                    rank,
                    PLACEMENT_COST[placement_id] * rng.uniform(0.85, 1.20),
                )
            )
            last_touch_event_id = exposure_event_id

            click_prob = np.clip(propensity + _placement_bonus(placement_id) + 0.04 * (row.variant == "treatment"), 0.03, 0.72)
            if rng.random() > click_prob:
                continue
            click_date = event_date + pd.to_timedelta(int(rng.integers(0, 3)), unit="D")
            click_event_id = f"TE{len(touch_events) + 1:08d}"
            touch_events.append(_touch_event(click_event_id, row.user_id, click_date, campaign_id, placement_id, product_id, "click", rank, 0.0))
            last_touch_event_id = click_event_id

            visit_prob = np.clip(propensity + 0.20 + 0.05 * (placement_id in {"PL01", "PL02", "PL07"}), 0.12, 0.88)
            if rng.random() > visit_prob:
                continue
            visit_date = click_date + pd.to_timedelta(int(rng.integers(0, 2)), unit="D")
            visit_event_id = f"TE{len(touch_events) + 1:08d}"
            touch_events.append(_touch_event(visit_event_id, row.user_id, visit_date, campaign_id, placement_id, product_id, "mall_visit", rank, 0.0))
            last_touch_event_id = visit_event_id

            detail_prob = np.clip(propensity + 0.16, 0.08, 0.80)
            if rng.random() > detail_prob:
                continue
            detail_date = visit_date + pd.to_timedelta(int(rng.integers(0, 2)), unit="D")
            detail_event_id = f"TE{len(touch_events) + 1:08d}"
            touch_events.append(_touch_event(detail_event_id, row.user_id, detail_date, campaign_id, placement_id, product_id, "product_detail", rank, 0.0))
            last_touch_event_id = detail_event_id

            intent_prob = np.clip(propensity + 0.08 + 0.07 * (row.variant == "treatment"), 0.04, 0.70)
            if rng.random() > intent_prob:
                continue
            intent_date = detail_date + pd.to_timedelta(int(rng.integers(0, 4)), unit="D")
            intent_event_id = f"TE{len(touch_events) + 1:08d}"
            touch_events.append(_touch_event(intent_event_id, row.user_id, intent_date, campaign_id, placement_id, product_id, "purchase_intent", rank, 0.0))
            last_touch_event_id = intent_event_id

            order_prob = np.clip(propensity * 0.55 + 0.13 + 0.08 * (row.variant == "treatment"), 0.02, 0.58)
            if order_created or rng.random() > order_prob:
                continue
            order_date = intent_date + pd.to_timedelta(int(rng.integers(1, 12)), unit="D")
            order_event_id = f"TE{len(touch_events) + 1:08d}"
            order_id = f"O{len(revenue_events) + 1:08d}"
            touch_events.append(_touch_event(order_event_id, row.user_id, order_date, campaign_id, placement_id, product_id, "order_create", rank, 0.0))
            last_touch_event_id = order_event_id
            order_created = True
            revenue_events.append(_revenue_event(order_id, row, product, campaign_id, product_id, last_touch_event_id, order_date, rng, repeat=False))

            if rng.random() < (0.12 + 0.16 * (product["is_bundle"]) + 0.05 * (row.app_active_level == "high")):
                repeat_date = order_date + pd.to_timedelta(int(rng.integers(35, 95)), unit="D")
                repeat_order_id = f"O{len(revenue_events) + 1:08d}"
                revenue_events.append(_revenue_event(repeat_order_id, row, product, campaign_id, product_id, last_touch_event_id, repeat_date, rng, repeat=True))

    touch_df = pd.DataFrame(touch_events).sort_values(["user_id", "event_date", "event_name"]).reset_index(drop=True)
    revenue_df = pd.DataFrame(revenue_events).sort_values(["user_id", "event_date", "order_id"]).reset_index(drop=True)
    return touch_df, revenue_df


def _generate_survey_feedback(
    users: pd.DataFrame,
    touch_events: pd.DataFrame,
    revenue_events: pd.DataFrame,
    rng: np.random.Generator,
) -> pd.DataFrame:
    exposed_users = set(touch_events.loc[touch_events["event_name"] == "exposure", "user_id"])
    mall_users = set(touch_events.loc[touch_events["event_name"] == "mall_visit", "user_id"])
    buyers = set(revenue_events.loc[revenue_events["refunded_flag"] == 0, "user_id"])
    tag_lookup = {tag: (category, text) for tag, category, text in VOC_TAGS}
    rows: list[dict[str, object]] = []
    sample = users.sample(n=min(900, len(users)), random_state=17)
    for row in sample.itertuples(index=False):
        tag_probs = {
            "low_awareness": 0.52 if row.user_id not in exposed_users else 0.18,
            "weak_entry": 0.44 if row.user_id not in mall_users else 0.15,
            "no_current_need": 0.30 if row.service_preference not in {"car_wash", "chauffeur"} else 0.18,
            "store_far": 0.48 if row.store_distance_bucket == "far" else 0.12,
            "too_many_units": 0.22 if row.service_preference in {"car_wash", "chauffeur"} else 0.10,
            "price_sensitive": 0.28 if row.city_tier in {"T3", "T4"} else 0.15,
            "service_quality_concern": 0.09,
            "prefers_competitor": 0.16,
        }
        if row.user_id in buyers:
            tag_probs = {tag: prob * 0.45 for tag, prob in tag_probs.items()}
        selected = [tag for tag, prob in tag_probs.items() if rng.random() < prob]
        if not selected:
            selected = [str(rng.choice(["low_awareness", "weak_entry", "no_current_need"]))]
        for tag in selected[:3]:
            category, text = tag_lookup[tag]
            rows.append(
                {
                    "feedback_id": f"FB{len(rows) + 1:07d}",
                    "user_id": row.user_id,
                    "feedback_tag": tag,
                    "feedback_category": category,
                    "feedback_text": text,
                    "severity_score": int(rng.integers(2, 6)),
                    "mentioned_flag": 1,
                }
            )
    return pd.DataFrame(rows)


def _build_daily_spend_inventory(touch_events: pd.DataFrame, campaigns: pd.DataFrame, placements: pd.DataFrame) -> pd.DataFrame:
    exposures = touch_events.loc[touch_events["event_name"] == "exposure"].copy()
    if exposures.empty:
        return pd.DataFrame()
    grouped = (
        exposures.groupby(["event_date", "campaign_id", "placement_id"], as_index=False)
        .agg(exposures=("user_id", "count"), spend=("event_cost", "sum"))
    )
    clicks = (
        touch_events.loc[touch_events["event_name"] == "click"]
        .groupby(["event_date", "campaign_id", "placement_id"], as_index=False)
        .agg(clicks=("user_id", "count"))
    )
    out = grouped.merge(clicks, on=["event_date", "campaign_id", "placement_id"], how="left").fillna({"clicks": 0})
    out = out.merge(campaigns[["campaign_id", "campaign_name"]], on="campaign_id", how="left")
    out = out.merge(placements[["placement_id", "placement_name", "channel_family"]], on="placement_id", how="left")
    out["inventory"] = (out["exposures"] * 1.18).round().astype(int)
    out["cpm"] = np.where(out["exposures"] > 0, out["spend"] / out["exposures"] * 1000, 0).round(2)
    out["cpc"] = np.where(out["clicks"] > 0, out["spend"] / out["clicks"], 0).round(2)
    out["spend"] = out["spend"].round(2)
    return out[
        [
            "event_date",
            "campaign_id",
            "campaign_name",
            "placement_id",
            "placement_name",
            "channel_family",
            "inventory",
            "exposures",
            "clicks",
            "spend",
            "cpm",
            "cpc",
        ]
    ]


def _solution_scores() -> pd.DataFrame:
    rows = [
        ("S01", "未找到精准人群", "基于已购用户画像做人群圈选", 9.2, 3.5, 2.0, 2.0, 3.2),
        ("S02", "营销触点曝光不足", "延长爱车板块和商城入口曝光周期", 8.8, 4.0, 2.5, 2.0, 2.9),
        ("S03", "商城入口弱", "优化商城入口位置和商品分类", 8.5, 5.5, 4.0, 3.0, 2.4),
        ("S04", "产品组合不灵活", "推出基础版和组合版权益包", 9.0, 6.0, 4.5, 3.5, 2.8),
        ("S05", "物料投入有限", "对精准画像用户增加 Push/短信频次", 7.5, 2.0, 2.0, 3.0, 1.9),
        ("S06", "服务覆盖有限", "与更多服务网点合作扩大覆盖", 7.0, 7.5, 7.0, 5.0, 1.7),
        ("S07", "产品认知不足", "增加内容推文和场景化教育", 7.8, 3.0, 2.5, 2.5, 2.1),
    ]
    df = pd.DataFrame(
        rows,
        columns=[
            "solution_id",
            "root_cause",
            "solution_name",
            "benefit_score",
            "difficulty_score",
            "budget_score",
            "risk_score",
            "expected_lift_pp",
        ],
    )
    df["priority_score"] = (df["benefit_score"] * 0.45 + df["expected_lift_pp"] * 0.9 - df["difficulty_score"] * 0.18 - df["budget_score"] * 0.12 - df["risk_score"] * 0.10).round(2)
    df["priority"] = pd.cut(
        df["priority_score"],
        bins=[-999, 3.6, 4.6, 999],
        labels=["P2", "P1", "P0"],
    ).astype(str)
    return df.sort_values(["priority", "priority_score"], ascending=[True, False]).reset_index(drop=True)


def _choice(rng: np.random.Generator, values: list[str], size: int, probs: list[float]) -> np.ndarray:
    return rng.choice(values, size=size, p=np.array(probs) / np.sum(probs))


def _select_campaign(row: object, rng: np.random.Generator) -> str:
    if row.lifecycle_stage == "dormant":
        return "CA06"
    if row.store_distance_bucket == "far" and rng.random() < 0.45:
        return "CA08"
    if row.service_preference == "car_wash":
        return "CA02"
    if row.service_preference == "chauffeur":
        return "CA03"
    if row.service_preference == "tire_repair":
        return "CA04"
    if row.app_active_level == "high":
        return "CA05"
    return str(rng.choice(["CA01", "CA07"], p=[0.58, 0.42]))


def _select_product(row: object, primary_product_id: str, rng: np.random.Generator) -> str:
    preference_map = {
        "car_wash": ["P001", "P002", "P008"],
        "chauffeur": ["P003", "P004", "P008"],
        "tire_repair": ["P005", "P007"],
        "maintenance": ["P006", "P008"],
        "travel_care": ["P007", "P008"],
        "combo": ["P008", "P007"],
    }
    if rng.random() < 0.62:
        return primary_product_id
    return str(rng.choice(preference_map[row.service_preference]))


def _placement_sequence(variant: str, primary_placement: str, rng: np.random.Generator) -> list[str]:
    if variant == "holdout":
        return ["PL01"] if rng.random() < 0.25 else []
    if variant == "control":
        sequence = [primary_placement]
        if rng.random() < 0.32:
            sequence.append("PL03")
        return sequence[:2]
    sequence = [primary_placement]
    for placement in ["PL01", "PL02", "PL04", "PL06", "PL07"]:
        if placement != primary_placement and rng.random() < 0.45:
            sequence.append(placement)
    return sequence[:4]


def _purchase_propensity(row: object, product: dict[str, object], variant: str) -> float:
    score = (
        0.10
        + 0.10 * (row.app_active_level == "high")
        + 0.07 * (row.vehicle_age_bucket == "0-1y")
        + 0.07 * (row.store_distance_bucket == "near")
        + 0.05 * (row.city_tier in {"T1", "T2"})
        + 0.05 * (row.lifecycle_stage == "service_due")
        + 0.12 * (row.service_preference == product["product_category"])
        + 0.06 * product["is_bundle"]
        + 0.07 * (variant == "treatment")
        - 0.07 * (row.store_distance_bucket == "far")
        - 0.05 * (row.lifecycle_stage == "dormant")
    )
    return float(np.clip(score + row.benefit_affinity_score * 0.25, 0.02, 0.76))


def _placement_bonus(placement_id: str) -> float:
    return {
        "PL01": 0.07,
        "PL02": 0.10,
        "PL03": 0.08,
        "PL04": 0.05,
        "PL05": 0.03,
        "PL06": 0.04,
        "PL07": 0.09,
        "PL08": 0.02,
    }[placement_id]


def _touch_event(
    event_id: str,
    user_id: str,
    event_date: pd.Timestamp,
    campaign_id: str,
    placement_id: str,
    product_id: str,
    event_name: str,
    touch_rank: int,
    event_cost: float,
) -> dict[str, object]:
    return {
        "touch_event_id": event_id,
        "user_id": user_id,
        "event_date": event_date.strftime("%Y-%m-%d"),
        "campaign_id": campaign_id,
        "placement_id": placement_id,
        "product_id": product_id,
        "event_name": event_name,
        "touch_rank": touch_rank,
        "event_cost": round(float(event_cost), 4),
    }


def _revenue_event(
    order_id: str,
    row: object,
    product: dict[str, object],
    campaign_id: str,
    product_id: str,
    attributed_touch_event_id: str,
    event_date: pd.Timestamp,
    rng: np.random.Generator,
    repeat: bool,
) -> dict[str, object]:
    discount = 0.08 if row.lifecycle_stage == "dormant" else 0.04
    if repeat:
        discount += 0.03
    gross_revenue = round(float(product["list_price"]) * (1 - discount + rng.normal(0, 0.015)), 2)
    service_cost = round(float(product["unit_cost"]) * rng.uniform(0.92, 1.10), 2)
    refunded = rng.random() < (0.035 + 0.04 * (row.store_distance_bucket == "far"))
    redeemed = rng.random() < (0.64 + 0.12 * (row.store_distance_bucket == "near") + 0.07 * repeat)
    if refunded:
        gross_revenue = round(gross_revenue * 0.15, 2)
    return {
        "revenue_event_id": f"RE{order_id[1:]}",
        "order_id": order_id,
        "user_id": row.user_id,
        "product_id": product_id,
        "campaign_id": campaign_id,
        "attributed_touch_event_id": attributed_touch_event_id,
        "event_date": event_date.strftime("%Y-%m-%d"),
        "gross_revenue": max(gross_revenue, 0.0),
        "service_cost": max(service_cost, 0.0),
        "gross_margin": round(max(gross_revenue - service_cost, 0.0), 2),
        "redeemed_flag": int(redeemed and not refunded),
        "refunded_flag": int(refunded),
        "repeat_purchase_flag": int(repeat),
    }
