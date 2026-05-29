"""数据读取、清洗和特征构造。"""

from __future__ import annotations

from pathlib import Path
from typing import Iterator

import pandas as pd

from .settings import (
    COVID_PATTERN,
    HIGH_EVIDENCE_PATTERN,
    LOW_EVIDENCE_PATTERN,
    TOPIC_KEYWORDS,
    USE_COLUMNS,
)


def normalize_text(series: pd.Series) -> pd.Series:
    """将空值变为空字符串，便于关键词匹配和长度计算。"""
    return series.fillna("").astype(str)


def classify_topic(text: str) -> str:
    """根据标题和摘要关键词，将论文粗略归入研究主题。"""
    text_lower = text.lower()
    for topic, keywords in TOPIC_KEYWORDS.items():
        if any(keyword in text_lower for keyword in keywords):
            return topic
    return "Other"


def classify_evidence_level(text: str) -> str:
    """根据常见循证医学研究类型关键词，近似判断论文证据等级。"""
    if HIGH_EVIDENCE_PATTERN.search(text):
        return "High-level evidence"
    if LOW_EVIDENCE_PATTERN.search(text):
        return "Low-level evidence"
    return "General evidence"


def iter_clean_chunks(data_path: Path, chunksize: int, sample: int | None = None) -> Iterator[pd.DataFrame]:
    """
    分块读取并清洗原始 metadata.csv。

    这里不一次性读取 1GB 以上的 CSV，而是每次处理一个 chunk。
    """
    rows_read = 0
    reader = pd.read_csv(
        data_path,
        usecols=USE_COLUMNS,
        dtype="string",
        chunksize=chunksize,
        low_memory=False,
    )

    for chunk in reader:
        if sample is not None:
            remain = sample - rows_read
            if remain <= 0:
                break
            chunk = chunk.head(remain)
            rows_read += len(chunk)

        chunk = chunk.copy()
        chunk["title"] = normalize_text(chunk["title"])
        chunk["abstract"] = normalize_text(chunk["abstract"])
        chunk["authors"] = normalize_text(chunk["authors"])
        chunk["journal"] = normalize_text(chunk["journal"]).replace("", "Unknown")
        chunk["source_x"] = normalize_text(chunk["source_x"]).replace("", "Unknown")

        chunk["publish_time"] = pd.to_datetime(chunk["publish_time"], errors="coerce")
        chunk = chunk.dropna(subset=["cord_uid", "publish_time"])
        if chunk.empty:
            continue

        text = (chunk["title"] + " " + chunk["abstract"]).str.lower()
        chunk["text_for_match"] = text
        chunk["year"] = chunk["publish_time"].dt.year.astype(int)
        chunk["month"] = chunk["publish_time"].dt.to_period("M").astype(str)
        chunk["title_length"] = chunk["title"].str.len()
        chunk["abstract_length"] = chunk["abstract"].str.len()
        chunk["author_count"] = chunk["authors"].apply(
            lambda x: 0 if not str(x).strip() else len(str(x).split(";"))
        )
        chunk["has_full_text"] = (
            chunk["pdf_json_files"].notna() | chunk["pmc_json_files"].notna()
        ).astype(int)
        chunk["is_covid_related"] = chunk["text_for_match"].str.contains(
            COVID_PATTERN, regex=True, na=False
        )
        chunk["topic"] = chunk["text_for_match"].apply(classify_topic)
        chunk["evidence_level"] = chunk["text_for_match"].apply(classify_evidence_level)
        chunk["high_level_evidence"] = (chunk["evidence_level"] == "High-level evidence").astype(int)

        yield chunk


def build_analysis_table(
    data_path: Path,
    chunksize: int,
    sample: int | None,
    output_dir: Path,
) -> pd.DataFrame:
    """构造后续统计和可视化使用的窄表。"""
    seen_uids: set[str] = set()
    feature_frames: list[pd.DataFrame] = []
    sample_rows: list[pd.DataFrame] = []
    total_rows = 0
    valid_date_rows = 0
    duplicated_rows = 0

    for chunk in iter_clean_chunks(data_path, chunksize, sample):
        total_rows += len(chunk)
        valid_date_rows += chunk["publish_time"].notna().sum()

        uid = chunk["cord_uid"].astype(str)
        duplicate_mask = uid.isin(seen_uids)
        duplicated_rows += int(duplicate_mask.sum())
        chunk = chunk.loc[~duplicate_mask].copy()
        seen_uids.update(chunk["cord_uid"].astype(str).tolist())
        if chunk.empty:
            continue

        feature_frames.append(
            chunk[
                [
                    "cord_uid",
                    "month",
                    "year",
                    "topic",
                    "evidence_level",
                    "title_length",
                    "abstract_length",
                    "author_count",
                    "has_full_text",
                    "high_level_evidence",
                    "is_covid_related",
                ]
            ].copy()
        )

        if sum(len(frame) for frame in sample_rows) < 5000:
            sample_rows.append(
                chunk[
                    [
                        "cord_uid",
                        "title",
                        "publish_time",
                        "authors",
                        "journal",
                        "source_x",
                        "month",
                        "topic",
                        "evidence_level",
                        "is_covid_related",
                    ]
                ].head(5000)
            )

    if not feature_frames:
        raise ValueError("没有读取到可分析数据，请检查 data/metadata.csv 路径。")

    analysis_df = pd.concat(feature_frames, ignore_index=True)
    pd.concat(sample_rows, ignore_index=True).head(5000).to_csv(
        output_dir / "cleaned_metadata_sample.csv", index=False
    )

    profile = pd.DataFrame(
        [
            {
                "metric": "rows_after_basic_cleaning",
                "value": int(total_rows),
                "description": "完成字段清洗和日期解析后进入处理流程的记录数",
            },
            {
                "metric": "valid_date_rows",
                "value": int(valid_date_rows),
                "description": "发表日期可解析的记录数",
            },
            {
                "metric": "duplicated_cord_uid_removed",
                "value": int(duplicated_rows),
                "description": "按 cord_uid 跨分块去重删除的重复记录数",
            },
            {
                "metric": "unique_papers_for_analysis",
                "value": int(len(analysis_df)),
                "description": "最终用于统计和可视化的唯一论文数",
            },
            {
                "metric": "covid_related_papers",
                "value": int(analysis_df["is_covid_related"].sum()),
                "description": "标题或摘要命中 COVID-19/SARS-CoV-2 关键词的论文数",
            },
        ]
    )
    profile.to_csv(output_dir / "dataset_profile.csv", index=False)
    return analysis_df
