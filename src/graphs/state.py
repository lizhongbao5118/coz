# 外包资料审计工作流状态定义
from typing import List, Dict, Optional, Any, Literal
from pydantic import BaseModel, Field
from utils.file.file import File


# ========== 图的输入输出定义 ==========

class GraphInput(BaseModel):
    """工作流输入参数"""
    files: List[File] = Field(..., description="用户上传的文件列表")


class GraphOutput(BaseModel):
    """工作流输出参数"""
    audit_conclusion: str = Field(default="", description="审计结论文本摘要")
    excel_report_url: str = Field(default="", description="Excel审计报告下载链接")


# ========== 全局状态定义 ==========

class GlobalState(BaseModel):
    """全局状态，包含整个工作流的数据流转"""
    # 输入数据
    files: List[File] = Field(default=[], description="上传的文件列表")
    
    # 文件分类结果
    file_mapping: Dict[str, List[Dict[str, Any]]] = Field(default={}, description="文件类型映射：{doc_type: [file_info_list]}")
    missing_docs: List[str] = Field(default=[], description="缺失的必交文档列表")
    error_message: str = Field(default="", description="错误消息")
    
    # OCR识别结果
    id_card_info: Dict[str, Any] = Field(default={}, description="身份证信息")
    graduation_cert_info: Dict[str, Any] = Field(default={}, description="毕业证书信息")
    
    # PDF文本提取结果
    pdf_texts: Dict[str, str] = Field(default={}, description="PDF文本内容：{doc_type: text}")
    
    # PDF信息抽取结果
    resume_info: Dict[str, Any] = Field(default={}, description="简历信息")
    interview_info: Dict[str, Any] = Field(default={}, description="面试评价信息")
    approval_info: Dict[str, Any] = Field(default={}, description="录用审批信息")
    safety_training_info: Dict[str, Any] = Field(default={}, description="安全培训信息")
    nda_info: Dict[str, Any] = Field(default={}, description="保密协议信息")
    onsite_management_info: Dict[str, Any] = Field(default={}, description="驻场管理信息")
    
    # 数据汇总
    audit_data: Dict[str, Any] = Field(default={}, description="汇总的审计数据")
    
    # 审计结果
    audit_results: List[Dict[str, Any]] = Field(default=[], description="审计规则检查结果列表")
    overall_result: str = Field(default="", description="总体审计结论：通过/有条件通过/不通过")
    
    # 输出数据
    audit_conclusion: str = Field(default="", description="审计结论文本")
    excel_report_url: str = Field(default="", description="Excel报告URL")


# ========== 各节点独立的Input/Output定义 ==========

# 1. 文件分类节点
class ClassifyFilesInput(BaseModel):
    """文件分类节点输入"""
    files: List[File] = Field(..., description="上传的文件列表")


class ClassifyFilesOutput(BaseModel):
    """文件分类节点输出"""
    file_mapping: Dict[str, List[Dict[str, Any]]] = Field(..., description="文件类型映射：{doc_type: [file_info_list]}")
    missing_docs: List[str] = Field(default=[], description="缺失的必交文档列表")
    error_message: str = Field(default="", description="错误消息")


# 2. 图片OCR节点
class OCRImagesInput(BaseModel):
    """图片OCR节点输入"""
    file_mapping: Dict[str, List[Dict[str, Any]]] = Field(..., description="文件类型映射：{doc_type: [file_info_list]}")


class OCRImagesOutput(BaseModel):
    """图片OCR节点输出"""
    id_card_info: Dict[str, Any] = Field(default={}, description="身份证信息")
    graduation_cert_info: Dict[str, Any] = Field(default={}, description="毕业证书信息")


# 3. PDF文本提取节点
class ExtractPDFTextInput(BaseModel):
    """PDF文本提取节点输入"""
    file_mapping: Dict[str, List[Dict[str, Any]]] = Field(..., description="文件类型映射：{doc_type: [file_info_list]}")


class ExtractPDFTextOutput(BaseModel):
    """PDF文本提取节点输出"""
    pdf_texts: Dict[str, str] = Field(..., description="PDF文本内容")


# 4. 简历信息抽取节点
class ExtractResumeInput(BaseModel):
    """简历信息抽取节点输入"""
    pdf_texts: Dict[str, str] = Field(..., description="所有PDF文档的文本内容字典")


class ExtractResumeOutput(BaseModel):
    """简历信息抽取节点输出"""
    resume_info: Dict[str, Any] = Field(..., description="简历结构化信息")


# 5. 面试评价信息抽取节点
class ExtractInterviewInput(BaseModel):
    """面试评价信息抽取节点输入"""
    pdf_texts: Dict[str, str] = Field(..., description="所有PDF文档的文本内容字典")


class ExtractInterviewOutput(BaseModel):
    """面试评价信息抽取节点输出"""
    interview_info: Dict[str, Any] = Field(..., description="面试评价结构化信息")


# 6. 录用审批信息抽取节点
class ExtractApprovalInput(BaseModel):
    """录用审批信息抽取节点输入"""
    pdf_texts: Dict[str, str] = Field(..., description="所有PDF文档的文本内容字典")


class ExtractApprovalOutput(BaseModel):
    """录用审批信息抽取节点输出"""
    approval_info: Dict[str, Any] = Field(..., description="录用审批结构化信息")


# 7. 安全培训信息抽取节点
class ExtractSafetyTrainingInput(BaseModel):
    """安全培训信息抽取节点输入"""
    pdf_texts: Dict[str, str] = Field(..., description="所有PDF文档的文本内容字典")


class ExtractSafetyTrainingOutput(BaseModel):
    """安全培训信息抽取节点输出"""
    safety_training_info: Dict[str, Any] = Field(..., description="安全培训结构化信息")


# 8. 保密协议信息抽取节点
class ExtractNDAInput(BaseModel):
    """保密协议信息抽取节点输入"""
    pdf_texts: Dict[str, str] = Field(..., description="所有PDF文档的文本内容字典")


class ExtractNDAOutput(BaseModel):
    """保密协议信息抽取节点输出"""
    nda_info: Dict[str, Any] = Field(..., description="保密协议结构化信息")


# 9. 驻场管理信息抽取节点
class ExtractOnsiteManagementInput(BaseModel):
    """驻场管理信息抽取节点输入"""
    pdf_texts: Dict[str, str] = Field(..., description="所有PDF文档的文本内容字典")


class ExtractOnsiteManagementOutput(BaseModel):
    """驻场管理信息抽取节点输出"""
    onsite_management_info: Dict[str, Any] = Field(..., description="驻场管理结构化信息")


# 10. 数据汇总节点
class AggregateDataInput(BaseModel):
    """数据汇总节点输入"""
    id_card_info: Dict[str, Any] = Field(default={}, description="身份证信息")
    graduation_cert_info: Dict[str, Any] = Field(default={}, description="毕业证书信息")
    resume_info: Dict[str, Any] = Field(default={}, description="简历信息")
    interview_info: Dict[str, Any] = Field(default={}, description="面试评价信息")
    approval_info: Dict[str, Any] = Field(default={}, description="录用审批信息")
    safety_training_info: Dict[str, Any] = Field(default={}, description="安全培训信息")
    nda_info: Dict[str, Any] = Field(default={}, description="保密协议信息")
    onsite_management_info: Dict[str, Any] = Field(default={}, description="驻场管理信息")


class AggregateDataOutput(BaseModel):
    """数据汇总节点输出"""
    audit_data: Dict[str, Any] = Field(..., description="汇总的审计数据")


# 11. 审计规则推理节点
class AuditRulesInput(BaseModel):
    """审计规则推理节点输入"""
    audit_data: Dict[str, Any] = Field(..., description="汇总的审计数据")


class AuditRulesOutput(BaseModel):
    """审计规则推理节点输出"""
    audit_results: List[Dict[str, Any]] = Field(..., description="审计规则检查结果")
    overall_result: str = Field(..., description="总体结论：通过/有条件通过/不通过")


# 12. 审计结论生成节点
class GenerateConclusionInput(BaseModel):
    """审计结论生成节点输入"""
    audit_results: List[Dict[str, Any]] = Field(..., description="审计规则检查结果")
    overall_result: str = Field(..., description="总体结论")


class GenerateConclusionOutput(BaseModel):
    """审计结论生成节点输出"""
    audit_conclusion: str = Field(..., description="审计结论文本")


# 13. Excel报告生成节点
class GenerateExcelReportInput(BaseModel):
    """Excel报告生成节点输入"""
    audit_results: List[Dict[str, Any]] = Field(..., description="审计规则检查结果")
    audit_conclusion: str = Field(..., description="审计结论文本")
    audit_data: Dict[str, Any] = Field(..., description="汇总的审计数据")
    overall_result: str = Field(..., description="总体审计结论")


class GenerateExcelReportOutput(BaseModel):
    """Excel报告生成节点输出"""
    excel_report_url: str = Field(..., description="Excel报告下载链接")


# ========== 审计规则配置 ==========

class AuditConfig(BaseModel):
    """审计规则配置参数"""
    degree_requirement: str = Field(default="本科", description="学位要求")
    work_years_threshold: int = Field(default=3, description="工作年限阈值（年）")
    interviewer_min_count: int = Field(default=2, description="面试官最少人数")
    interview_pass_score: int = Field(default=12, description="面试通过分数")
    standard_positions: List[str] = Field(
        default=[
            "软件工程师", "前端开发工程师", "后端开发工程师", 
            "测试工程师", "产品经理", "项目经理", 
            "数据分析师", "运维工程师", "架构师"
        ],
        description="标准岗位名称列表"
    )
    required_docs: List[str] = Field(
        default=[
            "身份证", "简历", "毕业证书", "面试评价表", 
            "录用审批表", "安全培训记录", "保密协议", "驻场员工管理"
        ],
        description="必交文档清单"
    )