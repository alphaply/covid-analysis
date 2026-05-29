"""全局配置、关键词规则和 warning 设置。"""

from __future__ import annotations

import re
import warnings
from pathlib import Path

# 屏蔽第三方库版本差异造成的非关键 warning，让课程运行输出更干净。
warnings.filterwarnings("ignore", message="Pandas requires version")
warnings.filterwarnings("ignore", category=FutureWarning, module="seaborn")

from statsmodels.tools.sm_exceptions import ConvergenceWarning

warnings.filterwarnings("ignore", category=ConvergenceWarning)

DATA_PATH = Path("data") / "metadata.csv"
OUTPUT_DIR = Path("outputs")

USE_COLUMNS = [
    "cord_uid",
    "title",
    "abstract",
    "publish_time",
    "authors",
    "journal",
    "source_x",
    "pdf_json_files",
    "pmc_json_files",
]

TOPIC_KEYWORDS = {
    "Vaccine": ["vaccine", "vaccination", "immunization", "booster", "mrna"],
    "Treatment": [
        "treatment",
        "therapy",
        "drug",
        "antiviral",
        "remdesivir",
        "hydroxychloroquine",
        "dexamethasone",
    ],
    "Diagnosis": ["diagnosis", "diagnostic", "testing", "test", "pcr", "rt-pcr", "screening"],
    "Epidemiology": [
        "epidemiology",
        "transmission",
        "incidence",
        "prevalence",
        "outbreak",
        "mortality",
    ],
    "Public Health": ["public health", "policy", "lockdown", "quarantine", "social distancing", "mask"],
    "Virology/Immunology": ["virus", "viral", "virology", "immunity", "immune", "antibody", "cytokine"],
}

COVID_PATTERN = re.compile(
    r"\b(?:covid[- ]?19|sars[- ]?cov[- ]?2|2019[- ]?ncov|novel coronavirus)\b",
    re.IGNORECASE,
)

HIGH_EVIDENCE_PATTERN = re.compile(
    r"\b(randomized trial|randomised trial|clinical trial|meta-analysis|"
    r"meta analysis|systematic review)\b",
    re.IGNORECASE,
)

LOW_EVIDENCE_PATTERN = re.compile(r"\b(case report|case series)\b", re.IGNORECASE)
