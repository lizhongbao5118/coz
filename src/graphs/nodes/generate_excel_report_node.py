# Excel报告生成节点
import json
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import DocumentGenerationClient, XLSXConfig
from graphs.state import GenerateExcelReportInput, GenerateExcelReportOutput


def generate_excel_report_node(
    state: GenerateExcelReportInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> GenerateExcelReportOutput:
    """
    title: Excel报告生成
    desc: 生成包含审计结论、结构化数据和整改建议的Excel报告
    integrations: 文档生成
    
    处理逻辑：
    1. 准备Sheet1数据：审计结论汇总
    2. 准备Sheet2数据：结构化数据明细
    3. 准备Sheet3数据：异常与整改建议
    4. 使用DocumentGenerationClient生成多Sheet Excel
    5. 返回Excel文件下载URL
    """
    ctx = runtime.context
    
    # 初始化文档生成客户端
    xlsx_config = XLSXConfig(header_bg_color="4472C4", auto_width=True)
    client = DocumentGenerationClient(xlsx_config=xlsx_config)
    
    # ===== Sheet1: 审计结论汇总 =====
    sheet1_data: List[Dict[str, Any]] = []
    
    # 添加审计规则检查结果
    for i, result in enumerate(state.audit_results, 1):
        check_item: str = result.get("check_item", "")
        passed: bool = result.get("passed", False)
        detail: str = result.get("detail", "")
        risk_level: str = result.get("risk_level", "")
        
        result_status: str = "通过" if passed else "未通过"
        
        sheet1_data.append({
            "序号": i,
            "审计项": check_item,
            "结果": result_status,
            "详细说明": detail,
            "风险等级": risk_level
        })
    
    # 添加总体结论行
    passed_count: int = sum(1 for r in state.audit_results if r.get("passed"))
    total_count: int = len(state.audit_results)
    
    sheet1_data.append({
        "序号": "",
        "审计项": "总体结论",
        "结果": state.audit_conclusion.split('\n')[0] if state.audit_conclusion else state.overall_result,
        "详细说明": f"共检查{total_count}项，通过{passed_count}项，未通过{total_count - passed_count}项",
        "风险等级": ""
    })
    
    # ===== Sheet2: 结构化数据明细 =====
    sheet2_data: List[Dict[str, Any]] = []
    
    audit_data: Dict[str, Any] = state.audit_data
    
    # 添加身份证信息
    if "id_card" in audit_data:
        id_card: Dict[str, Any] = audit_data["id_card"]
        sheet2_data.append({
            "文档类型": "身份证",
            "字段": "姓名",
            "值": id_card.get("name", "")
        })
        sheet2_data.append({
            "文档类型": "身份证",
            "字段": "身份证号",
            "值": id_card.get("id_number", "")
        })
        sheet2_data.append({
            "文档类型": "身份证",
            "字段": "民族",
            "值": id_card.get("ethnicity", "")
        })
        sheet2_data.append({
            "文档类型": "身份证",
            "字段": "出生日期",
            "值": id_card.get("birth_date", "")
        })
    
    # 添加毕业证书信息
    if "graduation_cert" in audit_data:
        graduation_cert: Dict[str, Any] = audit_data["graduation_cert"]
        sheet2_data.append({
            "文档类型": "毕业证书",
            "字段": "姓名",
            "值": graduation_cert.get("name", "")
        })
        sheet2_data.append({
            "文档类型": "毕业证书",
            "字段": "学位",
            "值": graduation_cert.get("degree", "")
        })
        sheet2_data.append({
            "文档类型": "毕业证书",
            "字段": "学校名称",
            "值": graduation_cert.get("school_name", "")
        })
        sheet2_data.append({
            "文档类型": "毕业证书",
            "字段": "专业",
            "值": graduation_cert.get("major", "")
        })
    
    # 添加简历信息
    if "resume" in audit_data:
        resume: Dict[str, Any] = audit_data["resume"]
        sheet2_data.append({
            "文档类型": "简历",
            "字段": "姓名",
            "值": resume.get("name", "")
        })
        sheet2_data.append({
            "文档类型": "简历",
            "字段": "电话",
            "值": resume.get("phone", "")
        })
        sheet2_data.append({
            "文档类型": "简历",
            "字段": "邮箱",
            "值": resume.get("email", "")
        })
        sheet2_data.append({
            "文档类型": "简历",
            "字段": "总工作年限",
            "值": f"{audit_data.get('total_work_years', 0)}年"
        })
    
    # 添加面试评价信息
    if "interview" in audit_data:
        interview: Dict[str, Any] = audit_data["interview"]
        sheet2_data.append({
            "文档类型": "面试评价表",
            "字段": "候选人姓名",
            "值": interview.get("candidate_name", "")
        })
        sheet2_data.append({
            "文档类型": "面试评价表",
            "字段": "面试官人数",
            "值": f"{interview.get('interviewer_count', 0)}人"
        })
        sheet2_data.append({
            "文档类型": "面试评价表",
            "字段": "总分",
            "值": f"{interview.get('total_score', 0)}分"
        })
        sheet2_data.append({
            "文档类型": "面试评价表",
            "字段": "面试结果",
            "值": interview.get("result", "")
        })
        sheet2_data.append({
            "文档类型": "面试评价表",
            "字段": "应聘岗位",
            "值": interview.get("position", "")
        })
    
    # 添加录用审批信息
    if "approval" in audit_data:
        approval: Dict[str, Any] = audit_data["approval"]
        sheet2_data.append({
            "文档类型": "录用审批表",
            "字段": "候选人姓名",
            "值": approval.get("candidate_name", "")
        })
        sheet2_data.append({
            "文档类型": "录用审批表",
            "字段": "岗位名称",
            "值": approval.get("position", "")
        })
        sheet2_data.append({
            "文档类型": "录用审批表",
            "字段": "部门",
            "值": approval.get("department", "")
        })
        sheet2_data.append({
            "文档类型": "录用审批表",
            "字段": "签字齐全",
            "值": "是" if approval.get("all_signatures_complete", False) else "否"
        })
        sheet2_data.append({
            "文档类型": "录用审批表",
            "字段": "有部门负责人签字",
            "值": "是" if approval.get("has_dept_head_signature", False) else "否"
        })
    
    # 添加安全培训信息
    if "safety_training" in audit_data:
        safety_training: Dict[str, Any] = audit_data["safety_training"]
        sheet2_data.append({
            "文档类型": "安全培训记录",
            "字段": "参训人姓名",
            "值": safety_training.get("trainee_name", "")
        })
        sheet2_data.append({
            "文档类型": "安全培训记录",
            "字段": "培训日期",
            "值": safety_training.get("training_date", "")
        })
        sheet2_data.append({
            "文档类型": "安全培训记录",
            "字段": "包含保密培训",
            "值": "是" if safety_training.get("has_confidentiality_training", False) else "否"
        })
        sheet2_data.append({
            "文档类型": "安全培训记录",
            "字段": "已签字确认",
            "值": "是" if safety_training.get("signed", False) else "否"
        })
    
    # 添加保密协议信息
    if "nda" in audit_data:
        nda: Dict[str, Any] = audit_data["nda"]
        sheet2_data.append({
            "文档类型": "保密协议",
            "字段": "乙方姓名",
            "值": nda.get("party_b", "")
        })
        sheet2_data.append({
            "文档类型": "保密协议",
            "字段": "签署日期",
            "值": nda.get("sign_date", "")
        })
        sheet2_data.append({
            "文档类型": "保密协议",
            "字段": "双方都已签字",
            "值": "是" if nda.get("both_signed", False) else "否"
        })
    
    # 添加驻场管理信息
    if "onsite_management" in audit_data:
        onsite: Dict[str, Any] = audit_data["onsite_management"]
        sheet2_data.append({
            "文档类型": "驻场员工管理",
            "字段": "员工姓名",
            "值": onsite.get("employee_name", "")
        })
        sheet2_data.append({
            "文档类型": "驻场员工管理",
            "字段": "驻场起始日期",
            "值": onsite.get("onsite_start_date", "")
        })
        sheet2_data.append({
            "文档类型": "驻场员工管理",
            "字段": "驻场结束日期",
            "值": onsite.get("onsite_end_date", "")
        })
        sheet2_data.append({
            "文档类型": "驻场员工管理",
            "字段": "驻场地点",
            "值": onsite.get("onsite_location", "")
        })
        sheet2_data.append({
            "文档类型": "驻场员工管理",
            "字段": "入职流程完整",
            "值": "是" if onsite.get("process_complete", False) else "否"
        })
    
    # ===== Sheet3: 异常与整改建议 =====
    sheet3_data: List[Dict[str, Any]] = []
    
    # 提取未通过项
    for result in state.audit_results:
        if not result.get("passed"):
            check_item: str = result.get("check_item", "")
            detail: str = result.get("detail", "")
            risk_level: str = result.get("risk_level", "")
            
            # 根据不同检查项生成整改建议
            suggestion: str = generate_suggestion(check_item, detail)
            
            sheet3_data.append({
                "问题描述": f"{check_item}未达标",
                "风险等级": risk_level,
                "整改建议": suggestion
            })
    
    # 如果所有项都通过，添加说明
    if not sheet3_data:
        sheet3_data.append({
            "问题描述": "无异常项",
            "风险等级": "低",
            "整改建议": "继续保持合规状态"
        })
    
    # ===== 生成Excel文件 =====
    # 注意：目前SDK只支持单sheet，需要分别生成多个文件或合并数据
    # 这里采用简化方案：生成一个包含所有数据的单sheet Excel
    
    # 合并所有数据到单个列表
    all_data: List[Dict[str, Any]] = []
    
    # 添加分隔行
    all_data.append({"---": "审计结论汇总 ---"})
    all_data.extend(sheet1_data)
    
    all_data.append({"---": "结构化数据明细 ---"})
    all_data.extend(sheet2_data)
    
    all_data.append({"---": "异常与整改建议 ---"})
    all_data.extend(sheet3_data)
    
    # 使用统一的字段名
    final_data: List[List[Any]] = [
        ["类型", "字段1", "字段2", "字段3", "字段4"]
    ]
    
    for item in all_data:
        if "---" in item:
            # 分隔行
            final_data.append([item["---"], "", "", "", ""])
        else:
            # 数据行
            row: List[Any] = []
            if "序号" in item:  # Sheet1数据
                row = [
                    item.get("序号", ""),
                    item.get("审计项", ""),
                    item.get("结果", ""),
                    item.get("详细说明", ""),
                    item.get("风险等级", "")
                ]
            elif "文档类型" in item:  # Sheet2数据
                row = [
                    item.get("文档类型", ""),
                    item.get("字段", ""),
                    item.get("值", ""),
                    "",
                    ""
                ]
            elif "问题描述" in item:  # Sheet3数据
                row = [
                    item.get("问题描述", ""),
                    item.get("风险等级", ""),
                    item.get("整改建议", ""),
                    "",
                    ""
                ]
            final_data.append(row)
    
    # 生成Excel文件
    excel_url: str = client.create_xlsx_from_2d_list(
        data=final_data,
        title="audit_report",
        sheet_name="审计报告",
        has_header=True
    )
    
    return GenerateExcelReportOutput(excel_report_url=excel_url)


def generate_suggestion(check_item: str, detail: str) -> str:
    """根据检查项生成整改建议"""
    suggestions: Dict[str, str] = {
        "学位是否本科及以上": "请核实学历证书信息，确保学历达到本科及以上要求",
        "工作时间是否3年以上": "请补充完整工作经历证明材料，确保工作年限达到3年要求",
        "是否有内部入职流程且流程完整": "请完善入职流程记录，确保包含必要环节（入职登记、资料提交、培训等）",
        "保密培训要求是否签字": "请补充保密培训签字确认记录",
        "面试结果是否通过": "请核实面试结果，确保面试评价为通过",
        "面试是否2人及以上且总分≥12分": "请核实面试官人数和评分，确保达到要求",
        "入职审批签字齐全且有部门负责人签字": "请补充完整的审批签字记录，特别是部门负责人签字",
        "岗位名称是否匹配": "请核实岗位名称，确保与标准岗位名称一致或包含关键词"
    }
    
    return suggestions.get(check_item, "请核实相关信息并补充完善")