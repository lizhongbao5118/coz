# 审计规则推理节点
from typing import List, Dict, Any, Optional
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import AuditRulesInput, AuditRulesOutput, AuditConfig


def audit_rules_node(
    state: AuditRulesInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AuditRulesOutput:
    """
    title: 审计规则推理
    desc: 执行8条审计规则检查，生成审计结果
    
    处理逻辑：
    1. 学位是否本科及以上
    2. 工作时间是否3年以上
    3. 是否有内部入职流程且流程完整
    4. 保密培训要求是否签字
    5. 面试结果是否通过
    6. 面试是否2人及以上且总分≥12分
    7. 入职审批签字齐全且有部门负责人签字
    8. 岗位名称是否匹配
    """
    ctx = runtime.context
    
    # 审计配置参数（可配置）
    audit_config: AuditConfig = AuditConfig()
    
    audit_data: Dict[str, Any] = state.audit_data
    audit_results: List[Dict[str, Any]] = []
    
    # ===== 规则1: 学位是否本科及以上 =====
    degree_result: Dict[str, Any] = check_degree_requirement(
        audit_data, 
        audit_config.degree_requirement
    )
    audit_results.append(degree_result)
    
    # ===== 规则2: 工作时间是否3年以上 =====
    work_years_result: Dict[str, Any] = check_work_years(
        audit_data,
        audit_config.work_years_threshold
    )
    audit_results.append(work_years_result)
    
    # ===== 规则3: 是否有内部入职流程且流程完整 =====
    process_result: Dict[str, Any] = check_onboarding_process(audit_data)
    audit_results.append(process_result)
    
    # ===== 规则4: 保密培训要求是否签字 =====
    confidentiality_result: Dict[str, Any] = check_confidentiality_training(audit_data)
    audit_results.append(confidentiality_result)
    
    # ===== 规则5: 面试结果是否通过 =====
    interview_result: Dict[str, Any] = check_interview_result(audit_data)
    audit_results.append(interview_result)
    
    # ===== 规则6: 面试是否2人及以上且总分≥12分 =====
    interview_score_result: Dict[str, Any] = check_interview_score(
        audit_data,
        audit_config.interviewer_min_count,
        audit_config.interview_pass_score
    )
    audit_results.append(interview_score_result)
    
    # ===== 规则7: 入职审批签字齐全且有部门负责人签字 =====
    approval_result: Dict[str, Any] = check_approval_signatures(audit_data)
    audit_results.append(approval_result)
    
    # ===== 规则8: 岗位名称是否匹配 =====
    position_result: Dict[str, Any] = check_position_match(
        audit_data,
        audit_config.standard_positions
    )
    audit_results.append(position_result)
    
    # ===== 生成总体结论 =====
    overall_result: str = generate_overall_result(audit_results)
    
    return AuditRulesOutput(
        audit_results=audit_results,
        overall_result=overall_result
    )


# ===== 辅助函数：各规则检查逻辑 =====

def check_degree_requirement(audit_data: Dict[str, Any], requirement: str) -> Dict[str, Any]:
    """检查学位要求"""
    highest_degree: Optional[str] = audit_data.get("highest_degree")
    
    if highest_degree:
        # 学位等级判断
        degree_levels: Dict[str, int] = {
            "专科": 1, "大专": 1,
            "本科": 2, "学士": 2,
            "硕士": 3, "研究生": 3,
            "博士": 4
        }
        
        current_level: int = degree_levels.get(highest_degree, 0)
        required_level: int = degree_levels.get(requirement, 2)
        
        passed: bool = current_level >= required_level
        detail: str = f"最高学位为{highest_degree}，要求为{requirement}及以上"
        risk_level: str = "高" if not passed else "低"
    else:
        passed: bool = False
        detail: str = "未找到学位信息"
        risk_level: str = "高"
    
    return {
        "check_item": "学位是否本科及以上",
        "passed": passed,
        "detail": detail,
        "risk_level": risk_level
    }


def check_work_years(audit_data: Dict[str, Any], threshold: int) -> Dict[str, Any]:
    """检查工作年限"""
    total_work_years: Optional[float] = audit_data.get("total_work_years")
    
    if total_work_years:
        passed: bool = total_work_years >= threshold
        detail: str = f"总工作年限为{total_work_years}年，要求为{threshold}年以上"
        risk_level: str = "中" if not passed else "低"
    else:
        passed: bool = False
        detail: str = "未找到工作年限信息"
        risk_level: str = "高"
    
    return {
        "check_item": "工作时间是否3年以上",
        "passed": passed,
        "detail": detail,
        "risk_level": risk_level
    }


def check_onboarding_process(audit_data: Dict[str, Any]) -> Dict[str, Any]:
    """检查入职流程完整性"""
    onsite_management: Optional[Dict[str, Any]] = audit_data.get("onsite_management")
    
    if onsite_management:
        process_complete: bool = onsite_management.get("process_complete", False)
        onboarding_process: List[Dict[str, Any]] = onsite_management.get("onboarding_process", [])
        
        # 检查流程步骤数量
        process_steps_count: int = len(onboarding_process)
        
        passed: bool = process_complete and process_steps_count >= 3
        detail: str = f"入职流程包含{process_steps_count}个步骤，流程完整性：{process_complete}"
        risk_level: str = "中" if not passed else "低"
    else:
        passed: bool = False
        detail: str = "未找到驻场管理信息"
        risk_level: str = "高"
    
    return {
        "check_item": "是否有内部入职流程且流程完整",
        "passed": passed,
        "detail": detail,
        "risk_level": risk_level
    }


def check_confidentiality_training(audit_data: Dict[str, Any]) -> Dict[str, Any]:
    """检查保密培训签字"""
    safety_training: Optional[Dict[str, Any]] = audit_data.get("safety_training")
    
    if safety_training:
        has_confidentiality: bool = safety_training.get("has_confidentiality_training", False)
        signed: bool = safety_training.get("signed", False)
        
        passed: bool = has_confidentiality and signed
        detail: str = f"保密培训内容：{has_confidentiality}，签字确认：{signed}"
        risk_level: str = "高" if not passed else "低"
    else:
        passed: bool = False
        detail: str = "未找到安全培训记录"
        risk_level: str = "高"
    
    return {
        "check_item": "保密培训要求是否签字",
        "passed": passed,
        "detail": detail,
        "risk_level": risk_level
    }


def check_interview_result(audit_data: Dict[str, Any]) -> Dict[str, Any]:
    """检查面试结果"""
    interview: Optional[Dict[str, Any]] = audit_data.get("interview")
    
    if interview:
        result: str = interview.get("result", "")
        
        passed: bool = result == "通过"
        detail: str = f"面试结果为：{result}"
        risk_level: str = "高" if not passed else "低"
    else:
        passed: bool = False
        detail: str = "未找到面试评价信息"
        risk_level: str = "高"
    
    return {
        "check_item": "面试结果是否通过",
        "passed": passed,
        "detail": detail,
        "risk_level": risk_level
    }


def check_interview_score(
    audit_data: Dict[str, Any],
    min_count: int,
    pass_score: int
) -> Dict[str, Any]:
    """检查面试官人数和总分"""
    interview: Optional[Dict[str, Any]] = audit_data.get("interview")
    
    if interview:
        interviewer_count: int = interview.get("interviewer_count", 0)
        total_score: int = interview.get("total_score", 0)
        
        count_ok: bool = interviewer_count >= min_count
        score_ok: bool = total_score >= pass_score
        
        passed: bool = count_ok and score_ok
        detail: str = f"面试官{interviewer_count}人（要求{min_count}人及以上），总分{total_score}分（要求{pass_score}分及以上）"
        risk_level: str = "中" if not passed else "低"
    else:
        passed: bool = False
        detail: str = "未找到面试评价信息"
        risk_level: str = "高"
    
    return {
        "check_item": "面试是否2人及以上且总分≥12分",
        "passed": passed,
        "detail": detail,
        "risk_level": risk_level
    }


def check_approval_signatures(audit_data: Dict[str, Any]) -> Dict[str, Any]:
    """检查录用审批签字"""
    approval: Optional[Dict[str, Any]] = audit_data.get("approval")
    
    if approval:
        all_complete: bool = approval.get("all_signatures_complete", False)
        has_dept_head: bool = approval.get("has_dept_head_signature", False)
        
        passed: bool = all_complete and has_dept_head
        detail: str = f"签字齐全：{all_complete}，有部门负责人签字：{has_dept_head}"
        risk_level: str = "高" if not passed else "低"
    else:
        passed: bool = False
        detail: str = "未找到录用审批信息"
        risk_level: str = "高"
    
    return {
        "check_item": "入职审批签字齐全且有部门负责人签字",
        "passed": passed,
        "detail": detail,
        "risk_level": risk_level
    }


def check_position_match(
    audit_data: Dict[str, Any],
    standard_positions: List[str]
) -> Dict[str, Any]:
    """检查岗位名称匹配"""
    # 从多个文档中提取岗位信息
    position_from_approval: Optional[str] = None
    position_from_interview: Optional[str] = None
    
    approval: Optional[Dict[str, Any]] = audit_data.get("approval")
    if approval:
        position_from_approval = approval.get("position")
    
    interview: Optional[Dict[str, Any]] = audit_data.get("interview")
    if interview:
        position_from_interview = interview.get("position")
    
    # 使用任意一个岗位信息进行匹配
    position: Optional[str] = position_from_approval or position_from_interview
    
    if position:
        # 模糊匹配：检查是否包含标准岗位关键词
        matched: bool = False
        matched_position: str = ""
        
        for standard_pos in standard_positions:
            # 检查是否包含标准岗位的关键词
            if standard_pos in position or position in standard_pos:
                matched = True
                matched_position = standard_pos
                break
        
        passed: bool = matched
        detail: str = f"岗位为{position}，匹配标准岗位：{matched_position if matched else '无匹配'}"
        risk_level: str = "中" if not passed else "低"
    else:
        passed: bool = False
        detail: str = "未找到岗位信息"
        risk_level: str = "高"
    
    return {
        "check_item": "岗位名称是否匹配",
        "passed": passed,
        "detail": detail,
        "risk_level": risk_level
    }


def generate_overall_result(audit_results: List[Dict[str, Any]]) -> str:
    """生成总体审计结论"""
    # 统计通过和未通过数量
    passed_count: int = 0
    failed_count: int = 0
    high_risk_count: int = 0
    
    for result in audit_results:
        if result.get("passed"):
            passed_count += 1
        else:
            failed_count += 1
            if result.get("risk_level") == "高":
                high_risk_count += 1
    
    # 根据规则通过情况判断总体结论
    # 有高风险项 -> 不通过
    # 有中等风险项 -> 有条件通过
    # 全部通过 -> 通过
    if high_risk_count > 0:
        return "不通过"
    elif failed_count > 0:
        return "有条件通过"
    else:
        return "通过"