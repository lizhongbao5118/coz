# 外包资料审计工作流主图编排
from typing import Dict, Any
from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    ClassifyFilesInput,
    ClassifyFilesOutput,
    OCRImagesInput,
    OCRImagesOutput,
    ExtractPDFTextInput,
    ExtractPDFTextOutput,
    ExtractResumeInput,
    ExtractResumeOutput,
    ExtractInterviewInput,
    ExtractInterviewOutput,
    ExtractApprovalInput,
    ExtractApprovalOutput,
    ExtractSafetyTrainingInput,
    ExtractSafetyTrainingOutput,
    ExtractNDAInput,
    ExtractNDAOutput,
    ExtractOnsiteManagementInput,
    ExtractOnsiteManagementOutput,
    AggregateDataInput,
    AggregateDataOutput,
    AuditRulesInput,
    AuditRulesOutput,
    GenerateConclusionInput,
    GenerateConclusionOutput,
    GenerateExcelReportInput,
    GenerateExcelReportOutput
)

# 导入所有节点函数
from graphs.nodes.classify_files_node import classify_files_node
from graphs.nodes.ocr_images_node import ocr_images_node
from graphs.nodes.extract_pdf_text_node import extract_pdf_text_node
from graphs.nodes.extract_resume_node import extract_resume_node
from graphs.nodes.extract_interview_node import extract_interview_node
from graphs.nodes.extract_approval_node import extract_approval_node
from graphs.nodes.extract_safety_training_node import extract_safety_training_node
from graphs.nodes.extract_nda_node import extract_nda_node
from graphs.nodes.extract_onsite_management_node import extract_onsite_management_node
from graphs.nodes.aggregate_data_node import aggregate_data_node
from graphs.nodes.audit_rules_node import audit_rules_node
from graphs.nodes.generate_conclusion_node import generate_conclusion_node
from graphs.nodes.generate_excel_report_node import generate_excel_report_node


# ========== 构建工作流图 ==========

builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# 添加所有节点
builder.add_node("classify_files", classify_files_node)
builder.add_node("ocr_images", ocr_images_node)
builder.add_node("extract_pdf_text", extract_pdf_text_node)
builder.add_node("extract_resume", extract_resume_node, metadata={"type": "agent", "llm_cfg": "config/extract_resume_llm_cfg.json"})
builder.add_node("extract_interview", extract_interview_node, metadata={"type": "agent", "llm_cfg": "config/extract_interview_llm_cfg.json"})
builder.add_node("extract_approval", extract_approval_node, metadata={"type": "agent", "llm_cfg": "config/extract_approval_llm_cfg.json"})
builder.add_node("extract_safety_training", extract_safety_training_node, metadata={"type": "agent", "llm_cfg": "config/extract_safety_training_llm_cfg.json"})
builder.add_node("extract_nda", extract_nda_node, metadata={"type": "agent", "llm_cfg": "config/extract_nda_llm_cfg.json"})
builder.add_node("extract_onsite_management", extract_onsite_management_node, metadata={"type": "agent", "llm_cfg": "config/extract_onsite_management_llm_cfg.json"})
builder.add_node("aggregate_data", aggregate_data_node)
builder.add_node("audit_rules", audit_rules_node)
builder.add_node("generate_conclusion", generate_conclusion_node, metadata={"type": "agent", "llm_cfg": "config/generate_conclusion_llm_cfg.json"})
builder.add_node("generate_excel_report", generate_excel_report_node)

# 设置入口点
builder.set_entry_point("classify_files")

# 添加边的连接关系
builder.add_edge("classify_files", "ocr_images")
builder.add_edge("classify_files", "extract_pdf_text")

# OCR和PDF提取完成后，并行执行6个信息抽取节点
# 每个抽取节点都需要等待OCR和PDF提取两个分支都完成
builder.add_edge(["ocr_images", "extract_pdf_text"], "extract_resume")
builder.add_edge(["ocr_images", "extract_pdf_text"], "extract_interview")
builder.add_edge(["ocr_images", "extract_pdf_text"], "extract_approval")
builder.add_edge(["ocr_images", "extract_pdf_text"], "extract_safety_training")
builder.add_edge(["ocr_images", "extract_pdf_text"], "extract_nda")
builder.add_edge(["ocr_images", "extract_pdf_text"], "extract_onsite_management")

# 6个抽取节点完成后，汇聚到数据汇总节点
builder.add_edge(
    [
        "extract_resume",
        "extract_interview",
        "extract_approval",
        "extract_safety_training",
        "extract_nda",
        "extract_onsite_management"
    ],
    "aggregate_data"
)

# 数据汇总后，执行审计规则推理
builder.add_edge("aggregate_data", "audit_rules")

# 审计规则推理后，生成审计结论
builder.add_edge("audit_rules", "generate_conclusion")

# 审计结论生成后，生成Excel报告
builder.add_edge("generate_conclusion", "generate_excel_report")

# Excel报告生成后，结束工作流
builder.add_edge("generate_excel_report", END)

# 编译图
main_graph = builder.compile()