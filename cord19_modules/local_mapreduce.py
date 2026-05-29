"""本地 MapReduce 思想模拟。"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Callable, Iterable

import pandas as pd


def local_map_reduce(
    records: Iterable[dict],
    mapper: Callable[[dict], Iterable[tuple[str, int]]],
) -> pd.DataFrame:
    """
    本地模拟 MapReduce。

    Map 阶段：mapper 将每条记录转换为若干个 (key, value)。
    Shuffle 阶段：把相同 key 的 value 放到同一个列表。
    Reduce 阶段：对同一 key 的 value 求和，得到最终计数。
    """
    shuffled: dict[str, list[int]] = defaultdict(list)
    for record in records:
        for key, value in mapper(record):
            shuffled[key].append(value)

    rows = [{"key": key, "count": int(sum(values))} for key, values in shuffled.items()]
    return pd.DataFrame(rows).sort_values("key").reset_index(drop=True)


def month_count_mapper(record: dict) -> Iterable[tuple[str, int]]:
    """MapReduce 任务 1：按月份统计论文数量。"""
    yield str(record["month"]), 1


def topic_count_mapper(record: dict) -> Iterable[tuple[str, int]]:
    """MapReduce 任务 2：按研究主题统计论文数量。"""
    yield str(record["topic"]), 1


def evidence_count_mapper(record: dict) -> Iterable[tuple[str, int]]:
    """MapReduce 任务 3：按证据等级统计论文数量。"""
    yield str(record["evidence_level"]), 1


def run_mapreduce_tasks(analysis_df: pd.DataFrame, output_dir: Path) -> dict[str, pd.DataFrame]:
    """运行 3 个本地 MapReduce 统计任务，并保存结果。"""
    report_df = analysis_df.loc[analysis_df["is_covid_related"]].copy()
    if report_df.empty:
        report_df = analysis_df.copy()

    records = report_df[["month", "topic", "evidence_level"]].to_dict("records")

    monthly = local_map_reduce(records, month_count_mapper).rename(
        columns={"key": "month", "count": "paper_count"}
    )
    topic = local_map_reduce(records, topic_count_mapper).rename(
        columns={"key": "topic", "count": "paper_count"}
    )
    evidence = local_map_reduce(records, evidence_count_mapper).rename(
        columns={"key": "evidence_level", "count": "paper_count"}
    )

    monthly.to_csv(output_dir / "mapreduce_monthly_publication_count.csv", index=False)
    topic.to_csv(output_dir / "mapreduce_topic_count.csv", index=False)
    evidence.to_csv(output_dir / "mapreduce_evidence_level_count.csv", index=False)

    pandas_monthly = report_df.groupby("month").size().rename("paper_count").reset_index()
    merged = monthly.merge(
        pandas_monthly,
        on="month",
        suffixes=("_mapreduce", "_pandas"),
        how="outer",
    ).fillna(0)
    merged["is_equal"] = (
        merged["paper_count_mapreduce"].astype(int)
        == merged["paper_count_pandas"].astype(int)
    )
    merged.to_csv(output_dir / "mapreduce_validation_monthly.csv", index=False)
    if not bool(merged["is_equal"].all()):
        raise AssertionError("MapReduce 月度统计结果与 Pandas groupby 结果不一致。")

    return {"monthly": monthly, "topic": topic, "evidence": evidence}
