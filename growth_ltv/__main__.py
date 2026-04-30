from __future__ import annotations

import argparse
from pathlib import Path

from .analysis import run_analysis
from .config import DEFAULT_CSV_DIR, DEFAULT_DB_PATH, DEFAULT_FIGURE_DIR, DEFAULT_REPORT_PATH, DEFAULT_SOLUTION_PATH
from .data_generation import generate_synthetic_data
from .database import build_database
from .solutions import score_solutions


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="车主 App 用车权益增长、增量 LTV 与归因分析")
    sub = parser.add_subparsers(dest="command", required=True)

    generate = sub.add_parser("generate", help="生成完全合成的用车权益增长数据")
    generate.add_argument("--out", type=Path, default=DEFAULT_CSV_DIR)
    generate.add_argument("--users", type=int, default=5000)
    generate.add_argument("--seed", type=int, default=42)

    build = sub.add_parser("build-db", help="将 CSV 导入 SQLite")
    build.add_argument("--csv-dir", type=Path, default=DEFAULT_CSV_DIR)
    build.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)

    analyze = sub.add_parser("analyze", help="执行 SQL、生成图表和中文报告")
    analyze.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    analyze.add_argument("--report", type=Path, default=DEFAULT_REPORT_PATH)
    analyze.add_argument("--figures", type=Path, default=DEFAULT_FIGURE_DIR)

    score = sub.add_parser("score-solutions", help="导出解决方案优先级矩阵")
    score.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    score.add_argument("--out", type=Path, default=DEFAULT_SOLUTION_PATH)

    run_all = sub.add_parser("run-all", help="一键生成数据、建库、分析、导出方案评分")
    run_all.add_argument("--users", type=int, default=5000)
    run_all.add_argument("--seed", type=int, default=42)
    run_all.add_argument("--csv-dir", type=Path, default=DEFAULT_CSV_DIR)
    run_all.add_argument("--db", type=Path, default=DEFAULT_DB_PATH)
    run_all.add_argument("--report", type=Path, default=DEFAULT_REPORT_PATH)
    run_all.add_argument("--figures", type=Path, default=DEFAULT_FIGURE_DIR)
    run_all.add_argument("--solutions", type=Path, default=DEFAULT_SOLUTION_PATH)

    args = parser.parse_args(argv)

    if args.command == "generate":
        result = generate_synthetic_data(args.out, n_users=args.users, seed=args.seed)
        _print_counts("CSV generated", result.row_counts)
        return

    if args.command == "build-db":
        counts = build_database(args.csv_dir, args.db)
        _print_counts(f"SQLite built: {args.db}", counts)
        return

    if args.command == "analyze":
        result = run_analysis(args.db, args.report, args.figures)
        _print_counts(f"Report generated: {result.report_path}", result.row_counts)
        return

    if args.command == "score-solutions":
        df = score_solutions(args.db, args.out)
        print(f"Solution priority exported: {args.out} ({len(df)} rows)")
        return

    if args.command == "run-all":
        generated = generate_synthetic_data(args.csv_dir, n_users=args.users, seed=args.seed)
        _print_counts("CSV generated", generated.row_counts)
        db_counts = build_database(args.csv_dir, args.db)
        _print_counts(f"SQLite built: {args.db}", db_counts)
        analysis = run_analysis(args.db, args.report, args.figures)
        _print_counts(f"Report generated: {analysis.report_path}", analysis.row_counts)
        solutions = score_solutions(args.db, args.solutions)
        print(f"Solution priority exported: {args.solutions} ({len(solutions)} rows)")
        return

    raise ValueError(f"Unsupported command: {args.command}")


def _print_counts(title: str, counts: dict[str, int]) -> None:
    print(title)
    for name, count in counts.items():
        print(f"  - {name}: {count:,}")


if __name__ == "__main__":
    main()
