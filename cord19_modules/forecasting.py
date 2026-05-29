"""时间序列趋势预测。"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing, Holt


def build_monthly_series(monthly_df: pd.DataFrame) -> pd.Series:
    """
    构造预测用月度时间序列。

    CORD-19 元数据在数据集尾部可能存在明显不完整月份。预测只使用月发表量
    达到 1000 篇以上的稳定月份，避免把“收录不完整”误认为真实研究热度下降。
    """
    monthly = monthly_df.copy()
    monthly["month"] = pd.to_datetime(monthly["month"] + "-01")
    monthly = monthly.sort_values("month").set_index("month")

    stable_monthly = monthly.loc[monthly["paper_count"] >= 1000].copy()
    if len(stable_monthly) >= 12:
        monthly = stable_monthly

    full_index = pd.date_range(monthly.index.min(), monthly.index.max(), freq="MS")
    return monthly["paper_count"].reindex(full_index, fill_value=0).astype(float)


def forecast_monthly_publications(
    monthly_df: pd.DataFrame,
    output_dir: Path,
    periods: int = 6,
) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    """使用 Holt/指数平滑趋势模型预测未来若干个月论文发表数量。"""
    series = build_monthly_series(monthly_df)

    if len(series) >= 12 and series.sum() > 0:
        try:
            model = ExponentialSmoothing(
                series,
                trend="add",
                seasonal=None,
                initialization_method="estimated",
            )
            fit = model.fit(optimized=True)
            forecast = fit.forecast(periods)
        except Exception:
            fit = Holt(series, initialization_method="estimated").fit(optimized=True)
            forecast = fit.forecast(periods)
    else:
        forecast_index = pd.date_range(
            series.index.max() + pd.offsets.MonthBegin(1),
            periods=periods,
            freq="MS",
        )
        forecast = pd.Series(float(series.iloc[-1]) if len(series) else 0.0, index=forecast_index)

    forecast = forecast.clip(lower=0).round().astype(int)
    result = pd.DataFrame(
        {
            "month": forecast.index.strftime("%Y-%m"),
            "forecast_paper_count": forecast.values,
        }
    )
    result.to_csv(output_dir / "forecast_result.csv", index=False)
    return result, series, forecast
