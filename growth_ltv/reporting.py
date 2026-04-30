from __future__ import annotations

import os
from pathlib import Path

import pandas as pd


REPORT_COLUMNS = {
    "funnel": {
        "stage": "漏斗阶段",
        "users": "用户数",
        "rate_of_eligible": "占可触达用户比例",
        "step_conversion_rate": "环节转化率",
    },
    "buyer_profile": {
        "dimension": "维度",
        "segment_value": "分群",
        "users": "用户数",
        "buyers": "购买用户",
        "buyer_rate": "购买率",
        "index_vs_average": "相对均值指数",
    },
    "voc": {
        "feedback_category": "VOC 类别",
        "feedback_tag": "VOC 标签",
        "mentions": "提及次数",
        "avg_severity": "平均严重度",
        "no_exposure_share": "未曝光占比",
        "no_mall_visit_share": "未访问商城占比",
        "buyer_rate": "购买率",
    },
    "product_ltv": {
        "product_category": "产品类别",
        "product_name": "产品包",
        "package_tier": "版本",
        "orders": "订单数",
        "gross_revenue": "收入",
        "gross_margin": "毛利",
        "margin_rate": "毛利率",
        "redemption_rate": "核销率",
        "refund_rate": "退款率",
        "repeat_purchase_rate": "复购率",
        "ltv_90d": "90 日 LTV",
    },
    "channel_roi": {
        "placement_type": "触点类型",
        "placement_name": "触点名称",
        "spend": "成本",
        "buyers": "购买用户",
        "gross_margin": "毛利",
        "cac": "CAC",
        "cpa": "CPA",
        "roas": "ROAS",
        "margin_roas": "毛利 ROAS",
        "payback_day": "回本天数",
    },
    "incrementality": {
        "variant": "实验组",
        "users": "用户数",
        "avg_pre_ltv": "实验前 LTV",
        "avg_post_ltv": "实验后 LTV",
        "buyer_rate": "购买率",
        "incremental_ltv_vs_holdout": "相对 holdout 增量 LTV",
        "did_ltv_vs_control": "相对 control DID",
        "incremental_buyer_rate_vs_holdout": "相对 holdout 增量购买率",
    },
    "solutions": {
        "solution_rank": "排序",
        "priority": "优先级",
        "root_cause": "根因",
        "solution_name": "方案",
        "benefit_score": "收益",
        "difficulty_score": "难度",
        "budget_score": "预算",
        "risk_score": "风险",
        "expected_lift_pp": "预期增量 pp",
        "priority_score": "综合分",
    },
}


def write_report(results: dict[str, pd.DataFrame], figure_paths: dict[str, Path], report_path: Path) -> Path:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    rel_figures = {name: os.path.relpath(path, report_path.parent) for name, path in figure_paths.items()}

    funnel = results["funnel"]
    order_stage = _row(funnel, "stage", "07_order_created")
    exposed_stage = _row(funnel, "stage", "02_exposed")
    top_profile = results["buyer_profile"].sort_values("index_vs_average", ascending=False).iloc[0]
    top_product = results["product_ltv"].sort_values("gross_margin", ascending=False).iloc[0]
    top_channel = results["channel_roi"].sort_values("margin_roas", ascending=False).iloc[0]
    treatment = results["incrementality"].loc[results["incrementality"]["variant"] == "treatment"].iloc[0]
    top_solution = results["solutions"].sort_values("solution_rank").iloc[0]

    lines: list[str] = [
        "# 车主 App 用车权益增长、增量 LTV 与归因分析报告",
        "",
        "## 0. 项目说明",
        "",
        "本项目是一个完全合成、脱敏的增长分析作品。业务语境统一抽象为车主 App、爱车板块、用车权益商城和 benefit services；数据、指标、产品包、活动、触点、预算均为模拟生成，不包含真实品牌、真实项目资料、真实客户数据或内部口径。",
        "",
        "分析主线采用 DMAIC/运营改善思路：定义问题、拆解 VOC 与根因、用行为数据验证、评估增量实验、量化 LTV 与归因偏差，最后给出资源优先级。",
        "",
        "## 1. Executive Summary",
        "",
        f"- 漏斗诊断：样本中可触达用户 {int(funnel.iloc[0]['users']):,} 人，曝光覆盖率为 {exposed_stage['rate_of_eligible']:.1%}，最终下单率为 {order_stage['rate_of_eligible']:.1%}。",
        f"- 用户画像：购买率指数最高的分群是 `{top_profile['dimension']} = {top_profile['segment_value']}`，相对平均购买率指数为 {top_profile['index_vs_average']:.2f}。",
        f"- 产品经济性：毛利贡献最高的产品包是 `{top_product['product_name']}`，毛利 {top_product['gross_margin']:,.0f}，90 日 LTV {top_product['ltv_90d']:,.0f}。",
        f"- 渠道效率：毛利 ROAS 最高触点是 `{top_channel['placement_name']}`，毛利 ROAS 为 {top_channel['margin_roas']:.2f}，CAC 为 {top_channel['cac']:.2f}。",
        f"- 增量实验：treatment 相对 holdout 的增量购买率为 {treatment['incremental_buyer_rate_vs_holdout']:.2%}，相对 control 的 DID LTV 为 {treatment['did_ltv_vs_control']:.2f}。",
        f"- 优先方案：P0 第一项是 `{top_solution['solution_name']}`，对应根因为 `{top_solution['root_cause']}`。",
        "",
        "## 2. 指标框架",
        "",
        "本项目不只看成交率，而是把用车权益增长拆成：触达覆盖、入口访问、商品理解、购买意向、订单收入、核销/退款、复购和 LTV。核心经营指标包括 CAC、CPA、ROAS、毛利 ROAS、payback period、incremental lift 和 attribution bias。",
        "",
        "## 3. 权益转化漏斗",
        "",
        f"![权益漏斗]({rel_figures['funnel']})",
        "",
        _table(results["funnel"], REPORT_COLUMNS["funnel"]),
        "",
        "诊断重点不是“有没有购买”，而是用户在曝光、商城访问和商品详情之间是否发生明显流失。如果曝光覆盖不足或入口访问弱，单纯优化价格通常不会带来稳定增长。",
        "",
        "## 4. 已购用户画像",
        "",
        f"![已购用户画像]({rel_figures['buyer_profile']})",
        "",
        _table(results["buyer_profile"].head(12), REPORT_COLUMNS["buyer_profile"]),
        "",
        "已购用户画像用于回答“谁更可能买”。如果高指数分群同时具备较高 App 活跃、较近服务距离和明确服务偏好，运营动作应从全量广播转为人群圈选与场景化触达。",
        "",
        "## 5. VOC 与行为数据交叉验证",
        "",
        f"![VOC 根因]({rel_figures['voc']})",
        "",
        _table(results["voc"].head(10), REPORT_COLUMNS["voc"]),
        "",
        "合成 VOC 被设计成可与行为链路互相校验：例如“触达不足”应对应更高的未曝光占比，“入口弱”应对应更高的未访问商城占比，“服务覆盖”应在远距离服务用户中更集中。",
        "",
        "## 6. 产品包 LTV 与单位经济",
        "",
        f"![产品 LTV]({rel_figures['product_ltv']})",
        "",
        _table(results["product_ltv"], REPORT_COLUMNS["product_ltv"]),
        "",
        "产品层面同时看收入、毛利、核销、退款和复购，避免只用 GMV 判断优先级。组合包可能带来更高客单价，但需要观察核销率和退款率是否侵蚀毛利。",
        "",
        "## 7. 渠道 CAC、ROAS 与回本",
        "",
        f"![渠道效率]({rel_figures['channel_roi']})",
        "",
        _table(results["channel_roi"], REPORT_COLUMNS["channel_roi"]),
        "",
        "渠道层面需要区分归因收入和真实增量。资源位、Push、短信、内容和活动页的成本结构不同，ROAS 高不等于增量高，后续要结合 holdout 或 DID。",
        "",
        "## 8. 触点归因偏差",
        "",
        f"![归因偏差]({rel_figures['attribution']})",
        "",
        _table(results["attribution"].head(16), {"attribution_model": "归因模型", "placement_name": "触点", "attributed_revenue": "归因收入", "revenue_share": "收入占比"}),
        "",
        "first-touch 更容易高估首次曝光资源位，last-touch 更容易高估活动承接页或商城入口，linear 和 time-decay 更适合辅助判断完整链路贡献。面试中可以重点讲：归因是决策口径，不等于因果增量。",
        "",
        "## 9. Holdout 增量实验与 DID",
        "",
        f"![增量实验]({rel_figures['incrementality']})",
        "",
        _table(results["incrementality"], REPORT_COLUMNS["incrementality"]),
        "",
        "实验分为 holdout、control、treatment。holdout 用于估算自然购买，control 代表普通触达，treatment 代表入口强化 + 精准触达 + 产品组合策略。DID 用来控制实验前 LTV 差异。",
        "",
        "## 10. 解决方案优先级",
        "",
        f"![解决方案矩阵]({rel_figures['solutions']})",
        "",
        _table(results["solutions"], REPORT_COLUMNS["solutions"]),
        "",
        "优先级矩阵不追求“所有事情都做”，而是把收益、难度、预算、风险和预期增量放到同一张表。P0 适合先做小流量验证，P1 放入下一轮需求池，P2 作为中长期能力建设或依赖条件成熟后再推进。",
        "",
        "## 11. 可复现性与脱敏边界",
        "",
        "- 数据通过 Python 随机生成，固定 seed 后结果可复现。",
        "- SQLite 建库和 8 份 SQL 可独立执行。",
        "- 报告、图表和方案优先级由 CLI 一键生成。",
        "- 不包含真实客户字段、内部数值、真实组织结构、真实项目文档或真实截图。",
        "",
    ]

    report_path.write_text("\n".join(lines), encoding="utf-8")
    return report_path


def write_result_tables(results: dict[str, pd.DataFrame], table_dir: Path) -> dict[str, Path]:
    table_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    for name, df in results.items():
        path = table_dir / f"{name}.csv"
        df.to_csv(path, index=False, encoding="utf-8-sig")
        paths[name] = path
    return paths


def _row(df: pd.DataFrame, column: str, value: str) -> pd.Series:
    matched = df.loc[df[column] == value]
    if matched.empty:
        raise ValueError(f"Missing expected row {column}={value}")
    return matched.iloc[0]


def _table(df: pd.DataFrame, column_map: dict[str, str], max_rows: int | None = None) -> str:
    out = df.copy()
    if max_rows is not None:
        out = out.head(max_rows)
    cols = [col for col in column_map if col in out.columns]
    out = out[cols].rename(columns=column_map)
    return _markdown_table(out)


def _markdown_table(df: pd.DataFrame) -> str:
    if df.empty:
        return "_无结果_"
    formatted = df.copy()
    for col in formatted.columns:
        formatted[col] = formatted[col].map(_format_value)
    header = "| " + " | ".join(formatted.columns) + " |"
    sep = "| " + " | ".join(["---"] * len(formatted.columns)) + " |"
    rows = ["| " + " | ".join(str(value) for value in row) + " |" for row in formatted.to_numpy()]
    return "\n".join([header, sep, *rows])


def _format_value(value: object) -> str:
    if pd.isna(value):
        return ""
    if isinstance(value, float):
        if abs(value) < 1 and value != 0:
            return f"{value:.2%}"
        if abs(value) >= 1000:
            return f"{value:,.0f}"
        return f"{value:.2f}"
    if isinstance(value, int):
        return f"{value:,}"
    return str(value)
