# CORD-19 医疗文献大数据分析

本项目用于课程设计“医疗 CORD-19（COVID-19 研究数据集）分析研究热点与证据分布”。代码基于 Python 对 CORD-19 `metadata.csv` 进行分块读取、数据清洗、MapReduce 思想统计、时间序列预测和可视化分析。

由于原始 `metadata.csv` 约 1.5GB，超过 GitHub 单文件 100MB 限制，仓库不会提交该文件。运行代码前需要自行下载数据并放到 `data/metadata.csv`。

## 功能概览

- 分块读取 CORD-19 元数据，避免一次性加载超大 CSV。
- 构造月份、研究主题、证据等级、作者数量、全文可用性等分析字段。
- 使用本地程序模拟 MapReduce 的 `map -> shuffle -> reduce` 过程。
- 完成月度论文数量、研究主题分布、证据等级分布等统计任务。
- 使用 Holt/指数平滑模型预测未来 6 个月论文发表数量。
- 生成趋势图、分类对比图、证据等级分布图和相关性热图。

## 环境要求

建议使用 Anaconda 或普通 Python 环境。需要的主要库如下：

```powershell
pip install pandas numpy matplotlib seaborn scikit-learn statsmodels
```

当前代码实际用到：

- `pandas`：分块读取、清洗、聚合数据
- `numpy`：数值处理
- `matplotlib`、`seaborn`：绘图
- `statsmodels`：Holt/指数平滑时间序列趋势预测

## 数据准备

从 Kaggle 或课程指定来源下载 CORD-19 数据集，将原始元数据文件放在以下路径：

```text
data/metadata.csv
```

如果数据文件放在其他位置，可以在运行时用 `--data` 指定路径。

注意：`data/metadata.csv` 已加入 `.gitignore`，不会被提交到 GitHub。

## 代码结构

入口脚本：

- `cord19_analysis.py`：只负责解析参数和串联完整流程。

功能模块：

- `cord19_modules/settings.py`：路径、字段、主题关键词、证据等级关键词。
- `cord19_modules/data_processing.py`：分块读取、数据清洗、特征构造。
- `cord19_modules/local_mapreduce.py`：本地 MapReduce 模拟和统计任务。
- `cord19_modules/forecasting.py`：时间序列趋势预测。
- `cord19_modules/visualization.py`：5 张图表绘制。
- `cord19_modules/reporting.py`：运行摘要输出。

辅助脚本：

- `scripts/build_first_version_docx.py`：生成报告初稿。
- `scripts/update_report_docx.py`：更新报告内容。

## 快速运行

先用 50000 行样本测试，运行速度较快：

```powershell
python cord19_analysis.py --sample 50000
```

如果样本数据中没有 COVID-19 关键词，脚本会自动回退到全部样本记录做统计，保证流程可以跑通。

全量分析 1GB 以上的 `metadata.csv`：

```powershell
python cord19_analysis.py
```

如需指定数据路径：

```powershell
python cord19_analysis.py --data D:\datasets\CORD-19\metadata.csv
```

如需调整每次分块读取的行数：

```powershell
python cord19_analysis.py --chunksize 200000
```

## 输出文件

运行后查看 `outputs/` 目录。

主要表格：

- `dataset_profile.csv`：数据规模、有效日期、去重数量、COVID-19 相关论文数量。
- `cleaned_metadata_sample.csv`：清洗后样例数据，便于报告展示。
- `mapreduce_monthly_publication_count.csv`：本地 MapReduce 统计的月度论文数量。
- `mapreduce_topic_count.csv`：本地 MapReduce 统计的研究主题论文数量。
- `mapreduce_evidence_level_count.csv`：本地 MapReduce 统计的证据等级论文数量。
- `mapreduce_validation_monthly.csv`：MapReduce 结果与 Pandas groupby 结果的一致性验证。
- `forecast_result.csv`：未来 6 个月论文发表数量预测结果。
- `run_summary.md`：本次运行摘要。

主要图表：

- `monthly_publication_trend.png`：月度论文发表数量趋势图。
- `publication_forecast.png`：历史月度论文数量与未来 6 个月预测。
- `topic_distribution.png`：不同研究主题论文数量对比图。
- `evidence_level_distribution.png`：不同证据等级论文数量对比图。
- `feature_correlation_heatmap.png`：元数据数值特征相关性热图。

## MapReduce 方案说明

代码没有直接依赖 Hadoop，而是在 `cord19_modules/local_mapreduce.py` 中实现本地 MapReduce 思想模拟：

- `mapper`：把每条论文记录转换为 `(key, 1)`。
- `shuffle`：把相同 `key` 的值放到一起。
- `reducer`：对同一 `key` 的所有值求和。

已经实现 3 个统计任务：

- 按月份统计论文数量。
- 按研究主题统计论文数量。
- 按证据等级统计论文数量。

报告中可以把这部分解释为“批处理模式下的 MapReduce 思想模拟”，适合单机课程实验环境；如果迁移到 Hadoop，只需要把 mapper/reducer 拆成独立脚本即可。

## 预测方法说明

预测指标为 COVID-19 相关论文的月度发表数量。模型使用 `statsmodels` 的指数平滑趋势模型：

- 时间粒度：月。
- 预测长度：未来 6 个月。
- 建模时只使用月发表量达到 1000 篇以上的稳定月份，避免把数据集尾部收录不完整误判为真实研究热度下降。
- 预测图中的橙色预测线从最后一个真实观测点开始连接，避免预测段和历史段视觉上断开。
- 负数预测会被裁剪为 0，避免出现不符合业务含义的论文数量。

该方法适合课程设计中的简单时间序列趋势预测，重点展示从历史发表趋势到未来短期趋势估计的分析过程。

## GitHub 提交说明

GitHub 普通仓库单个文件大小限制为 100MB，CORD-19 原始 `metadata.csv` 不能直接提交。推荐仓库只保存代码、报告、输出图表和小型结果表，原始数据由使用者按 README 放到本地 `data/` 目录。
