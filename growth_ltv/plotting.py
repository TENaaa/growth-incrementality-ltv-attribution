from __future__ import annotations

import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib-growth-ltv")
os.environ.setdefault("XDG_CACHE_HOME", "/tmp/matplotlib-growth-ltv-cache")
Path(os.environ["MPLCONFIGDIR"]).mkdir(parents=True, exist_ok=True)
Path(os.environ["XDG_CACHE_HOME"]).mkdir(parents=True, exist_ok=True)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


plt.rcParams.update(
    {
        "figure.dpi": 140,
        "savefig.bbox": "tight",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.sans-serif": ["PingFang SC", "Arial Unicode MS", "Heiti TC", "SimHei", "DejaVu Sans"],
        "axes.unicode_minus": False,
    }
)


def create_all_figures(results: dict[str, pd.DataFrame], figure_dir: Path) -> dict[str, Path]:
    figure_dir.mkdir(parents=True, exist_ok=True)
    figures = {
        "funnel": _plot_funnel(results["funnel"], figure_dir / "01_benefit_funnel.png"),
        "buyer_profile": _plot_buyer_profile(results["buyer_profile"], figure_dir / "02_buyer_profile.png"),
        "voc": _plot_voc(results["voc"], figure_dir / "03_voc_root_causes.png"),
        "product_ltv": _plot_product_ltv(results["product_ltv"], figure_dir / "04_product_ltv_unit_economics.png"),
        "channel_roi": _plot_channel_roi(results["channel_roi"], figure_dir / "05_channel_cac_roas.png"),
        "attribution": _plot_attribution(results["attribution"], figure_dir / "06_attribution_bias.png"),
        "incrementality": _plot_incrementality(results["incrementality"], figure_dir / "07_incrementality_did.png"),
        "solutions": _plot_solutions(results["solutions"], figure_dir / "08_solution_priority_matrix.png"),
    }
    return figures


def _plot_funnel(df: pd.DataFrame, path: Path) -> Path:
    data = df.copy()
    data["stage_label"] = data["stage"].str.replace(r"^\d+_", "", regex=True).str.replace("_", "\n")
    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    bars = ax.bar(data["stage_label"], data["users"], color="#2f6f73")
    ax.set_title("Benefit service conversion funnel")
    ax.set_ylabel("Users")
    ax.tick_params(axis="x", labelrotation=0, labelsize=8)
    ymax = max(float(data["users"].max()), 1.0)
    for bar, users, rate in zip(bars, data["users"], data["rate_of_eligible"]):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + ymax * 0.015, f"{int(users):,}\n{rate:.1%}", ha="center", va="bottom", fontsize=8)
    fig.savefig(path)
    plt.close(fig)
    return path


def _plot_buyer_profile(df: pd.DataFrame, path: Path) -> Path:
    data = df.sort_values("index_vs_average", ascending=False).head(10).copy()
    data["segment"] = data["dimension"] + " / " + data["segment_value"]
    fig, ax = plt.subplots(figsize=(8, 5.2))
    ax.barh(data["segment"][::-1], data["index_vs_average"][::-1], color="#5d7fba")
    ax.axvline(1.0, color="#888", linewidth=1, linestyle="--")
    ax.set_title("Buyer profile index vs. average")
    ax.set_xlabel("Index")
    fig.savefig(path)
    plt.close(fig)
    return path


def _plot_voc(df: pd.DataFrame, path: Path) -> Path:
    data = df.sort_values(["mentions", "avg_severity"], ascending=False).head(8).copy()
    fig, ax1 = plt.subplots(figsize=(8.2, 4.8))
    ax1.bar(data["feedback_tag"], data["mentions"], color="#bf7d3a", alpha=0.85)
    ax1.set_ylabel("Mentions")
    ax1.tick_params(axis="x", labelrotation=35)
    ax2 = ax1.twinx()
    ax2.plot(data["feedback_tag"], data["no_exposure_share"], marker="o", color="#2c6e49", label="No exposure share")
    ax2.plot(data["feedback_tag"], data["no_mall_visit_share"], marker="o", color="#713e5a", label="No mall visit share")
    ax2.set_ylabel("Share")
    ax2.set_ylim(0, 1)
    ax1.set_title("VOC root causes validated by behavior")
    ax2.legend(loc="upper right", fontsize=8)
    fig.savefig(path)
    plt.close(fig)
    return path


def _plot_product_ltv(df: pd.DataFrame, path: Path) -> Path:
    data = df.sort_values("gross_margin", ascending=False).copy()
    fig, ax1 = plt.subplots(figsize=(8.4, 4.8))
    ax1.bar(data["product_category"], data["gross_margin"], color="#33658a", label="Gross margin")
    ax1.set_ylabel("Gross margin")
    ax1.tick_params(axis="x", labelrotation=30)
    ax2 = ax1.twinx()
    ax2.plot(data["product_category"], data["ltv_90d"], color="#f26419", marker="o", label="90d LTV")
    ax2.set_ylabel("90-day LTV")
    ax1.set_title("Product unit economics and LTV")
    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(handles1 + handles2, labels1 + labels2, loc="upper right", fontsize=8)
    fig.savefig(path)
    plt.close(fig)
    return path


def _plot_channel_roi(df: pd.DataFrame, path: Path) -> Path:
    data = df.sort_values("margin_roas", ascending=False).copy()
    data["channel"] = data["placement_type"]
    fig, ax1 = plt.subplots(figsize=(8.4, 4.8))
    ax1.bar(data["channel"], data["margin_roas"].fillna(0), color="#517664", label="Margin ROAS")
    ax1.set_ylabel("Margin ROAS")
    ax1.tick_params(axis="x", labelrotation=30)
    ax2 = ax1.twinx()
    ax2.plot(data["channel"], data["cac"].fillna(0), color="#b02e0c", marker="o", label="CAC")
    ax2.set_ylabel("CAC")
    ax1.set_title("Channel efficiency: ROAS and CAC")
    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(handles1 + handles2, labels1 + labels2, loc="upper right", fontsize=8)
    fig.savefig(path)
    plt.close(fig)
    return path


def _plot_attribution(df: pd.DataFrame, path: Path) -> Path:
    pivot = df.pivot_table(index="placement_name", columns="attribution_model", values="revenue_share", aggfunc="sum").fillna(0)
    top_index = pivot.sum(axis=1).sort_values(ascending=False).head(6).index
    data = pivot.loc[top_index]
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    data.plot(kind="bar", ax=ax)
    ax.set_title("Revenue share by attribution model")
    ax.set_xlabel("Placement")
    ax.set_ylabel("Revenue share")
    ax.tick_params(axis="x", labelrotation=30)
    ax.legend(fontsize=8)
    fig.savefig(path)
    plt.close(fig)
    return path


def _plot_incrementality(df: pd.DataFrame, path: Path) -> Path:
    data = df.copy()
    fig, ax1 = plt.subplots(figsize=(7.2, 4.6))
    ax1.bar(data["variant"], data["buyer_rate"], color=["#8d99ae", "#457b9d", "#2a9d8f"])
    ax1.set_ylabel("Buyer rate")
    ax1.set_ylim(0, max(0.01, float(data["buyer_rate"].max()) * 1.25))
    ax2 = ax1.twinx()
    ax2.plot(data["variant"], data["avg_post_ltv"], color="#e76f51", marker="o")
    ax2.set_ylabel("Avg post LTV")
    ax1.set_title("Holdout incrementality and DID")
    fig.savefig(path)
    plt.close(fig)
    return path


def _plot_solutions(df: pd.DataFrame, path: Path) -> Path:
    color_map = {"P0": "#2a9d8f", "P1": "#e9c46a", "P2": "#e76f51"}
    data = df.copy()
    fig, ax = plt.subplots(figsize=(8, 5.2))
    sizes = 90 + data["expected_lift_pp"] * 55
    ax.scatter(
        data["difficulty_score"],
        data["benefit_score"],
        s=sizes,
        c=data["priority"].map(color_map).fillna("#999"),
        alpha=0.82,
        edgecolor="white",
        linewidth=1.0,
    )
    for row in data.itertuples(index=False):
        ax.text(row.difficulty_score + 0.08, row.benefit_score + 0.03, row.solution_id, fontsize=9)
    ax.set_xlabel("Difficulty")
    ax.set_ylabel("Business benefit")
    ax.set_title("Solution priority matrix")
    ax.grid(True, linestyle=":", alpha=0.3)
    fig.savefig(path)
    plt.close(fig)
    return path
