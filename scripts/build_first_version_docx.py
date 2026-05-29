from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt


BASE = Path(__file__).resolve().parents[1]
SOURCE = BASE / "人工232王子洋1230206038_课程报告_续写完成.docx"
OUTPUT = BASE / "人工232王子洋1230206038_课程报告_第一版_期刊文献增强.docx"


def set_chinese_font(doc: Document) -> None:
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


def main() -> None:
    doc = Document(str(SOURCE))

    replacements = {
        "[1]": "[CORD-19数据集]",
        "[2]": "[WHO研究库]",
        "[3]": "[LitCovid数据库]",
        "[4]": "[CORD-19论文]",
        "[5]": "[循证医学定义]",
        "[6]": "[EVIPNet]",
        "[7]": "[FAIR原则]",
        "[8]": "[医疗大数据综述]",
    }
    for para in doc.paragraphs:
        for run in para.runs:
            text = run.text
            for old, new in replacements.items():
                text = text.replace(old, new)
            run.text = text

    anchor = next(
        p for p in doc.paragraphs if "本课设侧重课程实践" in p.text
    )
    body_style = anchor.style
    additions = [
        (
            "Colavizza 等在 PLOS ONE 发表的 CORD-19 科学计量研究指出，CORD-19 与 Web of "
            "Science 中明确聚焦 COVID-19 和冠状病毒的文献具有较高覆盖重合度，但数据集也包含"
            "部分更宽泛的病毒学和公共卫生研究内容[CORD-19科学计量]。这提示本项目在预处理中"
            "需要通过标题和摘要关键词筛选 COVID-19 相关论文，而不能简单把全部 CORD-19 记录都"
            "视为同一研究对象。"
        ),
        (
            "在文献计量研究方面，Zyoud 和 Al-Jabi 基于 Scopus 数据库分析了疫情早期 "
            "COVID-19 研究产出，发现截至 2020 年 6 月 19 日已检索到 19044 篇相关文献，"
            "研究热点集中在临床特征、病理机制与治疗设计、感染控制以及母婴结局等方向"
            "[COVID文献计量]。这一结论说明，COVID-19 研究在短时间内形成了高度集中的主题"
            "集群，也为本项目按月份和主题统计 CORD-19 论文提供了方法依据。"
        ),
        (
            "Abd-Alrazaq 等使用机器学习方法对 CORD-19 中 2020 年 1 月至 7 月的 28904 篇 "
            "COVID-19 文献进行自动化主题分析，指出自动化数据挖掘能够在文献快速增长时帮助"
            "研究者把握主题结构和演化趋势[COVID文献机器学习综述]。该研究与本课设的技术路线"
            "一致，即通过程序化清洗、主题规则、批处理统计和可视化方法提高医学文献分析效率。"
        ),
        (
            "Liu 等基于 PubMed 和 Embase 构建 COVID-19 医学文献证据图谱，发现疫情早期文献"
            "主要集中于临床特征和诊断，心理健康、人工智能应用、不同系统病理生理机制等方向仍"
            "存在研究空白[COVID证据图谱]。因此，本课设不仅统计论文数量，也进一步设计研究主题"
            "和证据等级分析，以体现医学文献大数据对科研资源配置和证据缺口识别的支持作用。"
        ),
    ]
    for text in additions:
        para = anchor.insert_paragraph_before(text)
        para.style = body_style
        para.paragraph_format.first_line_indent = Pt(21)
        para.paragraph_format.line_spacing = 1.5

    paras = list(doc.paragraphs)
    ref_start = next(
        i for i, p in enumerate(paras) if p.text.strip().startswith("[CORD-19数据集]")
    )
    appendix_start = next(
        i for i in range(ref_start + 1, len(paras)) if not paras[i].text.strip().startswith("[")
    )
    for para in paras[ref_start:appendix_start]:
        element = para._element
        element.getparent().remove(element)

    insert_anchor = list(doc.paragraphs)[ref_start]
    refs = [
        "[CORD-19数据集]\tCOVID-19 Open Research Dataset Challenge (CORD-19)[EB/OL]. "
        "[2026-05-20]. https://www.kaggle.com/datasets/allen-institute-for-ai/CORD-19-research-challenge.",
        "[WHO研究库]\tWorld Health Organization. Global research on coronavirus disease "
        "(COVID-19)[EB/OL]. [2026-05-20]. https://www.who.int/emergencies/diseases/"
        "novel-coronavirus-2019/global-research-on-novel-coronavirus-2019-ncov.",
        "[LitCovid数据库]\tLARSEN K L, LINARES B M. LitCovid: A Database of Coronavirus "
        "Research[J/OL]. Medical Reference Services Quarterly, 2021, 40(1): 103-109. "
        "DOI:10.1080/02763869.2021.1873639.",
        "[CORD-19论文]\tWANG L L, LO K, CHANDRASEKHAR Y, et al. CORD-19: The COVID-19 "
        "Open Research Dataset[A/OL]. arXiv, 2020[2026-05-20]. http://arxiv.org/abs/2004.10706. "
        "DOI:10.48550/arXiv.2004.10706.",
        "[CORD-19科学计量]\tCOLAVIZZA G, COSTAS R, TRAAG V A, et al. A scientometric overview "
        "of CORD-19[J/OL]. PLOS ONE, 2021, 16(1): e0244839. DOI:10.1371/journal.pone.0244839.",
        "[COVID文献计量]\tZYOUD S H, AL-JABI S W. Mapping the situation of research on "
        "coronavirus disease-19 (COVID-19): a preliminary bibliometric analysis during the early "
        "stage of the outbreak[J/OL]. BMC Infectious Diseases, 2020, 20:561. "
        "DOI:10.1186/s12879-020-05293-z.",
        "[COVID文献机器学习综述]\tABD-ALRAZAQ A, SCHNEIDER J, MIFSUD B, et al. "
        "A Comprehensive Overview of the COVID-19 Literature: Machine Learning-Based Bibliometric "
        "Analysis[J/OL]. Journal of Medical Internet Research, 2021, 23(3): e23703. "
        "DOI:10.2196/23703.",
        "[COVID证据图谱]\tLIU N, CHEE M L, NIU C, et al. Coronavirus disease 2019 (COVID-19): "
        "an evidence map of medical literature[J/OL]. BMC Medical Research Methodology, 2020, "
        "20:177. DOI:10.1186/s12874-020-01059-y.",
        "[循证医学定义]\tSACKETT D L, ROSENBERG W M C, GRAY J A M, et al. Evidence based "
        "medicine: what it is and what it is not[J]. BMJ, 1996, 312(7023): 71-72. "
        "DOI:10.1136/bmj.312.7023.71.",
        "[FAIR原则]\tWILKINSON M D, DUMONTIER M, AALBERSBERG I J, et al. The FAIR Guiding "
        "Principles for scientific data management and stewardship[J]. Scientific Data, 2016, "
        "3:160018. DOI:10.1038/sdata.2016.18.",
        "[医疗大数据综述]\tIMRAN S, MAHMOOD T, MORSHED A, SELLIS T. Big Data Analytics in "
        "Healthcare: A Systematic Literature Review and Roadmap for Practical Implementation[J]. "
        "IEEE/CAA Journal of Automatica Sinica, 2021, 8(1): 1-22. DOI:10.1109/JAS.2020.1003384.",
        "[医疗大数据管理]\tDASH S, SHAKYAWAR S K, SHARMA M, et al. Big data in healthcare: "
        "management, analysis and future prospects[J/OL]. Journal of Big Data, 2019, 6:54. "
        "DOI:10.1186/s40537-019-0217-0.",
        "[医疗数据挖掘综述]\tISLAM M S, HASAN M M, WANG X, et al. A Systematic Review on "
        "Healthcare Analytics: Application and Theoretical Perspective of Data Mining[J/OL]. "
        "Healthcare, 2018, 6(2):54. DOI:10.3390/healthcare6020054.",
        "[生物医学大数据综述]\tLUO J, WU M, GOPUKUMAR D, ZHAO Y. Big Data Application in "
        "Biomedical Research and Health Care: A Literature Review[J/OL]. Biomedical Informatics "
        "Insights, 2016, 8:1-10. DOI:10.4137/BII.S31559.",
    ]

    for ref in refs:
        para = insert_anchor.insert_paragraph_before(ref)
        try:
            para.style = "Bibliography"
        except KeyError:
            pass
        para.paragraph_format.first_line_indent = Pt(-54)
        para.paragraph_format.left_indent = Pt(54)
        para.paragraph_format.line_spacing = 1.15

    extra_replacements = {
        "医疗大数据分析研究指出，NoSQL 数据库、分布式处理和分析模型在医疗大数据实践中具有重要作用[医疗大数据综述]。": (
            "医疗大数据分析研究指出，NoSQL 数据库、分布式处理和分析模型在医疗大数据实践中具有重要作用"
            "[医疗大数据综述][医疗大数据管理][医疗数据挖掘综述][生物医学大数据综述]。"
        )
    }
    for para in doc.paragraphs:
        for run in para.runs:
            for old, new in extra_replacements.items():
                if old in run.text:
                    run.text = run.text.replace(old, new)

    set_chinese_font(doc)
    doc.save(str(OUTPUT))
    print(OUTPUT)


if __name__ == "__main__":
    main()
