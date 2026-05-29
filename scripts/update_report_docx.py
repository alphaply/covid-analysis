from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


base = Path(".")
docx_path = next(base.glob("*自动恢复*.docx"))
out_path = base / "人工232王子洋1230206038_课程报告_续写完成.docx"
arch_img = base / "outputs" / "chapter4_decision_support_architecture.png"

doc = Document(str(docx_path))

# 修正已有第三章中的文件名小错误。
for para in doc.paragraphs:
    if "cord19_local_mapreduce.py" in para.text:
        for run in para.runs:
            run.text = run.text.replace(
                "cord19_local_mapreduce.py", "cord19_modules/local_mapreduce.py"
            )


def remove_paragraph(paragraph):
    element = paragraph._element
    element.getparent().remove(element)


# 删除第 4 章空壳到参考文献结束，保留附录。
paras = list(doc.paragraphs)
start = next(i for i, p in enumerate(paras) if p.text.strip() == "行业洞察与系统架构")
appendix = next(i for i, p in enumerate(paras) if p.text.strip() == "附录 A")
for para in paras[start:appendix]:
    remove_paragraph(para)

appendix_para = next(p for p in doc.paragraphs if p.text.strip() == "附录 A")


def insert_before_ref(text="", style=None):
    para = appendix_para.insert_paragraph_before(text)
    if style:
        para.style = style
    return para


def add_body(text):
    para = insert_before_ref(text, "正文1")
    para.paragraph_format.first_line_indent = Pt(21)
    para.paragraph_format.line_spacing = 1.5
    return para


def add_heading(text, level):
    return insert_before_ref(text, f"Heading {level}")


def add_caption(text):
    para = insert_before_ref(text, "Caption")
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return para


def add_picture(path, width_inches=6.2):
    para = insert_before_ref("")
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run()
    run.add_picture(str(path), width=Inches(width_inches))
    return para


add_heading("行业洞察与系统架构", 1)
add_heading("研究热点与证据分布洞察", 2)
add_body(
    "从本项目的统计结果看，CORD-19 数据集中 COVID-19 相关论文数量在疫情暴发后快速增长，"
    "说明突发公共卫生事件会显著推动医学研究主题的集中爆发。月度论文趋势图显示，相关文献在 "
    "2020 年和 2021 年形成高峰，反映出全球科研机构在病毒传播、临床诊疗、疫苗研发和公共卫生"
    "干预等方面进行了密集研究。"
)
add_body(
    "从研究主题分布看，治疗、诊断、流行病学和疫苗是 COVID-19 文献中的主要方向。其中，"
    "Treatment 和 Diagnosis 主题数量较高，说明疫情期间临床诊疗和检测技术是研究重点；"
    "Epidemiology 和 Vaccine 主题也占有较大比例，反映出疫情传播规律和疫苗研发对公共卫生"
    "治理的重要意义。"
)
add_body(
    "从证据等级分布看，一般证据类论文数量明显高于高等级证据论文。该结果符合突发疫情早期研究"
    "的特点：在疾病机制尚不明确、临床样本持续积累的阶段，病例报告、观察性研究和机制性研究更"
    "容易快速发表，而随机对照试验、系统综述和 Meta 分析等高等级证据通常需要更长时间形成。"
    "循证医学强调将最佳研究证据、临床经验和患者价值结合起来进行决策[5]，因此在使用 CORD-19 "
    "文献支持医学决策时，不能只关注论文数量，还需要关注证据质量。"
)
add_body(
    "从行业应用角度看，医学文献大数据分析的价值不仅在于描述已有研究数量，还在于发现研究空白"
    "和证据不足领域。对于论文数量多但高等级证据较少的主题，应加强临床试验、系统综述和证据整合；"
    "对于短期内快速增长的主题，应结合公共卫生事件背景进行动态监测，为科研资源配置和政策响应"
    "提供参考。"
)

add_heading("行业应用建议", 2)
add_body(
    "第一，建立面向医学科研管理的研究热点监测机制。科研管理部门可以定期接入 CORD-19、PubMed "
    "和 WHO COVID-19 Research Database 等文献资源，按月份、主题和关键词监测研究热度变化。当某一"
    "主题在短期内快速增长时，系统可以提示该方向可能成为新的研究热点，从而辅助科研立项、基金布局"
    "和专家研判。"
)
add_body(
    "第二，建立面向循证医学的证据等级筛选机制。医院、科研机构和公共卫生部门在使用 COVID-19 "
    "文献时，应区分一般研究、病例报告、临床试验、系统综述和 Meta 分析等不同证据类型。对于临床"
    "诊疗和公共卫生政策相关问题，应优先检索和汇总高等级证据，同时保留低等级证据作为早期线索和"
    "补充材料。"
)
add_body(
    "第三，建设可复用的数据治理与分析流程。FAIR 原则强调科学数据应具有可发现、可访问、可互操作"
    "和可复用的特征[7]。因此，医学文献分析系统应保留原始数据、清洗规则、主题词表、模型版本和"
    "可视化结果，使分析过程能够被追溯和复现。这对于课程实验、科研管理和长期医学知识库建设都具有"
    "重要意义。"
)

add_heading("行业智能决策支持系统架构设计", 2)
add_body(
    "结合本项目的数据处理流程和行业应用目标，可以设计一个面向 COVID-19 医学文献分析的行业智能"
    "决策支持系统。该系统由数据源层、存储层、处理层、分析层、应用层和反馈闭环组成，如图 4-1 所示。"
)
if arch_img.exists():
    add_picture(arch_img, 6.3)
    add_caption("图 4-1 行业智能决策支持系统架构图")
add_body(
    "数据源层负责接入 CORD-19 metadata.csv、PubMed、WHO 文献数据库以及论文全文 JSON 等多源数据。"
    "存储层使用 HDFS 保存原始数据和批处理结果，使用 MongoDB 或 HBase 保存清洗后的论文元数据、"
    "主题标签和证据等级标签。处理层负责分块清洗、去重、日期解析、MapReduce 统计和批处理调度。"
    "分析层负责研究热点识别、证据等级分析和时间序列趋势预测。应用层面向科研人员、医院管理者和"
    "公共卫生部门提供研究热点看板、证据检索和辅助决策功能。"
)
add_body(
    "该系统还应设计反馈闭环。用户检索行为、专家审核意见和后续研究结果可以回流到系统中，用于优化"
    "主题词表、证据等级规则和预测模型。医疗大数据分析研究指出，NoSQL 数据库、分布式处理和分析模型"
    "在医疗大数据实践中具有重要作用[8]。因此，本系统采用“数据湖 + 文档数据库 + 批处理分析 + 可视化"
    "应用”的组合架构，能够兼顾海量数据存储、灵活查询和行业决策支持。"
)

add_heading("总结与展望", 1)
add_body(
    "本文以 CORD-19 数据集为研究对象，围绕 COVID-19 相关医学文献的研究热点与证据分布完成了大数据"
    "课程设计。项目首先分析了数据集的规模、字段类型和数据质量，采用分块读取、缺失值处理、日期解析、"
    "跨分块去重和关键词规则构造分析特征；随后设计了 HDFS 与 MongoDB 相结合的大数据存储方案，并从"
    "分片、复制和 CAP 理论角度分析了存储设计中的权衡。"
)
add_body(
    "在大数据处理方面，项目使用 Python 本地模拟 MapReduce 的 Map、Shuffle 和 Reduce 过程，完成了"
    "月度论文数量、研究主题数量和证据等级数量三个统计任务。统计结果显示，COVID-19 相关论文在疫情"
    "暴发后快速增长，治疗、诊断、流行病学和疫苗是主要研究方向；同时，一般证据类论文占比较高，高等级"
    "证据论文相对较少，说明医学文献数量增长并不必然等同于高质量证据充分。"
)
add_body(
    "在预测分析方面，项目使用指数平滑时间序列趋势模型对未来 6 个月论文发表数量进行预测，并通过趋势图"
    "展示历史数据与预测结果。该方法能够体现医学研究热度随时间变化的趋势，但也存在一定局限：预测结果"
    "依赖历史数据质量和收录完整性，不能完全代表真实世界未来论文发表数量。因此，在实际应用中还需要结合"
    "数据库更新频率、疫情阶段、期刊收录范围和专家判断进行综合解释。"
)
add_body(
    "总体来看，本项目完成了从数据获取、数据清洗、存储设计、MapReduce 统计、时间序列预测到可视化和"
    "系统架构设计的完整流程，较好地体现了大数据技术在医疗行业中的应用逻辑。未来可以从三个方面继续完善："
    "第一，引入更精细的自然语言处理方法，如主题模型、命名实体识别和文本相似度计算，提高研究主题识别准确率；"
    "第二，引入引用关系、期刊影响力和临床试验注册信息，构建更加完整的证据评价体系；第三，将单机 Python "
    "分析流程迁移到 Spark、Hive 或真实 NoSQL 集群环境中，提高系统处理更大规模医学文献数据的能力。"
)

insert_before_ref("参考文献", "Normal")
refs = [
    "[1]\tCOVID-19 Open Research Dataset Challenge (CORD-19)[EB/OL]. [2026-05-20]. https://www.kaggle.com/datasets/allen-institute-for-ai/CORD-19-research-challenge.",
    "[2]\tWorld Health Organization. Global research on coronavirus disease (COVID-19)[EB/OL]. [2026-05-20]. https://www.who.int/emergencies/diseases/novel-coronavirus-2019/global-research-on-novel-coronavirus-2019-ncov.",
    "[3]\tLARSEN K L, LINARES B M. LitCovid: A Database of Coronavirus Research[J/OL]. Medical Reference Services Quarterly, 2021, 40(1): 103-109. DOI:10.1080/02763869.2021.1873639.",
    "[4]\tWANG L L, LO K, CHANDRASEKHAR Y, et al. CORD-19: The COVID-19 Open Research Dataset[A/OL]. arXiv, 2020[2026-05-20]. http://arxiv.org/abs/2004.10706. DOI:10.48550/arXiv.2004.10706.",
    "[5]\tSACKETT D L, ROSENBERG W M C, GRAY J A M, et al. Evidence based medicine: what it is and what it is not[J]. BMJ, 1996, 312(7023): 71-72. DOI:10.1136/bmj.312.7023.71.",
    "[6]\tWorld Health Organization. Evidence-Informed Policy Network (EVIPNet)[EB/OL]. [2026-05-24]. https://www.who.int/initiatives/evidence-informed-policy-network.",
    "[7]\tWILKINSON M D, DUMONTIER M, AALBERSBERG I J, et al. The FAIR Guiding Principles for scientific data management and stewardship[J]. Scientific Data, 2016, 3:160018. DOI:10.1038/sdata.2016.18.",
    "[8]\tIMRAN S, MAHMOOD T, MORSHED A, SELLIS T. Big Data Analytics in Healthcare: A Systematic Literature Review and Roadmap for Practical Implementation[J]. IEEE/CAA Journal of Automatica Sinica, 2021, 8(1): 1-22. DOI:10.1109/JAS.2020.1003384.",
]
for ref in refs:
    para = insert_before_ref(ref, "Bibliography")
    para.paragraph_format.first_line_indent = Pt(-18)
    para.paragraph_format.left_indent = Pt(18)

# 统一新增和已有文字的中文字体，避免渲染时中英文混排字体漂移。
for para in doc.paragraphs:
    for run in para.runs:
        if not run.text:
            continue
        if para.style and para.style.name.startswith("Heading"):
            run.font.name = "黑体"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        else:
            run.font.name = "宋体"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

doc.save(str(out_path))
print(out_path)
