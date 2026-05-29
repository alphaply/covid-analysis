"""图表绘制。"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def setup_plot_style() -> None:
    """设置统一绘图风格。"""
    sns.set_theme(style="whitegrid", font="DejaVu Sans")
    plt.rcParams["axes.unicode_minus"] = False


def plot_monthly_trend(monthly_df: pd.DataFrame, output_dir: Path) -> None:
    """绘制月度论文发表数量趋势图。"""
    monthly = monthly_df.copy()
    monthly["month_dt"] = pd.to_datetime(monthly["month"] + "-01")
    monthly = monthly.sort_values("month_dt")

    plt.figure(figsize=(12, 6))
    sns.lineplot(data=monthly, x="month_dt", y="paper_count", marker="o", linewidth=2)
    plt.title("Monthly Publication Trend of COVID-19 Related Papers")
    plt.xlabel("Month")
    plt.ylabel("Number of Papers")
    plt.tight_layout()
    plt.savefig(output_dir / "monthly_publication_trend.png", dpi=200)
    plt.close()


def plot_forecast(series: pd.Series, forecast: pd.Series, output_dir: Path) -> None:
    """
    绘制历史月度论文数和未来 6 个月预测值。

    为了让图形连续，预测线从最后一个真实观测点开始，再连接未来预测点。
    """
    forecast_line = pd.concat([series.tail(1), forecast])

    plt.figure(figsize=(12, 6))
    plt.plot(series.index, series.values, label="Historical", linewidth=2)
    plt.plot(
        forecast_line.index,
        forecast_line.values,
        label="Forecast",
        linestyle="--",
        marker="o",
        linewidth=2,
        color="#ff7f0e",
    )
    plt.title("Time Series Forecast of Monthly COVID-19 Related Publications")
    plt.xlabel("Month")
    plt.ylabel("Number of Papers")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "publication_forecast.png", dpi=200)
    plt.close()


def plot_topic_distribution(topic_df: pd.DataFrame, output_dir: Path) -> None:
    """绘制不同研究主题论文数量分类对比图。"""
    topic = topic_df.sort_values("paper_count", ascending=False)

    plt.figure(figsize=(11, 6))
    sns.barplot(data=topic, x="paper_count", y="topic", palette="viridis")
    plt.title("Publication Count by Research Topic")
    plt.xlabel("Number of Papers")
    plt.ylabel("Research Topic")
    plt.tight_layout()
    plt.savefig(output_dir / "topic_distribution.png", dpi=200)
    plt.close()


def plot_evidence_distribution(evidence_df: pd.DataFrame, output_dir: Path) -> None:
    """绘制不同证据等级论文数量对比图。"""
    order = ["High-level evidence", "General evidence", "Low-level evidence"]
    evidence = evidence_df.copy()
    evidence["evidence_level"] = pd.Categorical(
        evidence["evidence_level"],
        categories=order,
        ordered=True,
    )
    evidence = evidence.sort_values("evidence_level")

    plt.figure(figsize=(9, 6))
    sns.barplot(data=evidence, x="evidence_level", y="paper_count", palette="Set2")
    plt.title("Publication Count by Evidence Level")
    plt.xlabel("Evidence Level")
    plt.ylabel("Number of Papers")
    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig(output_dir / "evidence_level_distribution.png", dpi=200)
    plt.close()


def plot_correlation_heatmap(analysis_df: pd.DataFrame, output_dir: Path) -> None:
    """绘制数值特征相关性热图。"""
    feature_df = analysis_df[
        [
            "year",
            "title_length",
            "abstract_length",
            "author_count",
            "has_full_text",
            "high_level_evidence",
        ]
    ].copy()
    corr = feature_df.corr(numeric_only=True)

    plt.figure(figsize=(9, 7))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="Blues", square=True)
    plt.title("Correlation Heatmap of CORD-19 Metadata Features")
    plt.tight_layout()
    plt.savefig(output_dir / "feature_correlation_heatmap.png", dpi=200)
    plt.close()


def create_visualizations(
    analysis_df: pd.DataFrame,
    mapreduce_results: dict[str, pd.DataFrame],
    forecast_series: pd.Series,
    forecast: pd.Series,
    output_dir: Path,
) -> None:
    """生成课程报告需要的 5 张图表。"""
    setup_plot_style()
    plot_monthly_trend(mapreduce_results["monthly"], output_dir)
    plot_forecast(forecast_series, forecast, output_dir)
    plot_topic_distribution(mapreduce_results["topic"], output_dir)
    plot_evidence_distribution(mapreduce_results["evidence"], output_dir)
    plot_correlation_heatmap(analysis_df, output_dir)
