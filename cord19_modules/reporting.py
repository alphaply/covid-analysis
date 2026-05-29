"""运行摘要输出。"""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def write_run_summary(output_dir: Path, analysis_df: pd.DataFrame, forecast_df: pd.DataFrame) -> None:
    """写入简短运行摘要，方便检查本次输出。"""
    summary = [
        "# CORD-19 Analysis Run Summary",
        "",
        f"- Papers used for analysis: {len(analysis_df)}",
        f"- COVID-19 related papers: {int(analysis_df['is_covid_related'].sum())}",
        f"- Forecast months: {', '.join(forecast_df['month'].astype(str).tolist())}",
        "",
        "Generated figures:",
        "- monthly_publication_trend.png",
        "- publication_forecast.png",
        "- topic_distribution.png",
        "- evidence_level_distribution.png",
        "- feature_correlation_heatmap.png",
    ]
    (output_dir / "run_summary.md").write_text("\n".join(summary), encoding="utf-8")
