"""CORD-19 数据分析入口脚本。

运行示例：
    python cord19_analysis.py --sample 50000
    python cord19_analysis.py
"""

from __future__ import annotations

import argparse
from pathlib import Path

from cord19_modules.settings import DATA_PATH, OUTPUT_DIR
from cord19_modules.data_processing import build_analysis_table
from cord19_modules.forecasting import forecast_monthly_publications
from cord19_modules.local_mapreduce import run_mapreduce_tasks
from cord19_modules.reporting import write_run_summary
from cord19_modules.visualization import create_visualizations


def parse_args() -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        description="CORD-19 metadata 本地 MapReduce、时间序列预测和可视化分析"
    )
    parser.add_argument(
        "--data",
        type=Path,
        default=DATA_PATH,
        help="CORD-19 metadata.csv 路径，默认 data/metadata.csv",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=OUTPUT_DIR,
        help="输出目录，默认 outputs",
    )
    parser.add_argument(
        "--sample",
        type=int,
        default=None,
        help="只读取前 N 行进行快速测试；不传则全量运行",
    )
    parser.add_argument(
        "--chunksize",
        type=int,
        default=100_000,
        help="Pandas 分块读取行数，默认 100000",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_dir = args.output
    output_dir.mkdir(parents=True, exist_ok=True)

    if not args.data.exists():
        raise FileNotFoundError(f"找不到数据文件：{args.data}")

    analysis_df = build_analysis_table(
        data_path=args.data,
        chunksize=args.chunksize,
        sample=args.sample,
        output_dir=output_dir,
    )
    mapreduce_results = run_mapreduce_tasks(analysis_df, output_dir)
    forecast_df, forecast_series, forecast = forecast_monthly_publications(
        mapreduce_results["monthly"],
        output_dir,
        periods=6,
    )
    create_visualizations(
        analysis_df=analysis_df,
        mapreduce_results=mapreduce_results,
        forecast_series=forecast_series,
        forecast=forecast,
        output_dir=output_dir,
    )
    write_run_summary(output_dir, analysis_df, forecast_df)

    print("分析完成。主要输出文件位于：", output_dir.resolve())
    print("图表：")
    for name in [
        "monthly_publication_trend.png",
        "publication_forecast.png",
        "topic_distribution.png",
        "evidence_level_distribution.png",
        "feature_correlation_heatmap.png",
    ]:
        print(" -", output_dir / name)


if __name__ == "__main__":
    main()
