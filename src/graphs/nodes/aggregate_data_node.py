# 结构化数据汇总节点
import json
from typing import Dict, Any, List, Optional
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import AggregateDataInput, AggregateDataOutput


def aggregate_data_node(
    state: AggregateDataInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AggregateDataOutput:
    """
    title: 结构化数据汇总
    desc: 合并所有文档提取结果，执行预处理和跨文档校验
    
    处理逻辑：
    1. 合并所有文档提取的结构化信息
    2. 计算总工作年限（从简历）
    3. 确定最高学位（从毕业证书）
    4. 跨文档姓名一致性校验
    5. 生成统一的audit_data JSON
    """
    ctx = runtime.context
    
    # 初始化审计数据字典
    audit_data: Dict[str, Any] = {}
    
    # ===== 1. 基本信息汇总 =====
    # 从身份证提取姓名
    id_card_name: Optional[str] = None
    if state.id_card_info:
        id_card_name = state.id_card_info.get("name")
        audit_data["id_card"] = state.id_card_info
    
    # 从毕业证书提取学位
    highest_degree: Optional[str] = None
    if state.graduation_cert_info:
        degree: Optional[str] = state.graduation_cert_info.get("degree")
        if degree:
            highest_degree = degree
        audit_data["graduation_cert"] = state.graduation_cert_info
    
    # ===== 2. 简历信息处理 =====
    if state.resume_info:
        # 计算总工作年限
        total_work_years: float = 0.0
        if "total_work_years" in state.resume_info:
            total_work_years = float(state.resume_info.get("total_work_years", 0))
        else:
            # 如果没有直接提供，从工作经历计算
            work_experience: List[Dict[str, Any]] = state.resume_info.get("work_experience", [])
            total_months: int = 0
            for work in work_experience:
                duration_months: int = work.get("duration_months", 0)
                total_months += duration_months
            total_work_years = total_months / 12.0
        
        audit_data["resume"] = state.resume_info
        audit_data["total_work_years"] = round(total_work_years, 2)
    
    # ===== 3. 面试评价信息处理 =====
    if state.interview_info:
        audit_data["interview"] = state.interview_info
    
    # ===== 4. 录用审批信息处理 =====
    if state.approval_info:
        audit_data["approval"] = state.approval_info
    
    # ===== 5. 安全培训信息处理 =====
    if state.safety_training_info:
        audit_data["safety_training"] = state.safety_training_info
    
    # ===== 6. 保密协议信息处理 =====
    if state.nda_info:
        audit_data["nda"] = state.nda_info
    
    # ===== 7. 驻场管理信息处理 =====
    if state.onsite_management_info:
        audit_data["onsite_management"] = state.onsite_management_info
    
    # ===== 8. 跨文档姓名一致性校验 =====
    name_list: List[str] = []
    if id_card_name:
        name_list.append(id_card_name)
    
    # 从简历提取姓名
    if state.resume_info and state.resume_info.get("name"):
        name_list.append(state.resume_info.get("name"))
    
    # 从面试评价提取候选人姓名
    if state.interview_info and state.interview_info.get("candidate_name"):
        name_list.append(state.interview_info.get("candidate_name"))
    
    # 从录用审批提取候选人姓名
    if state.approval_info and state.approval_info.get("candidate_name"):
        name_list.append(state.approval_info.get("candidate_name"))
    
    # 从安全培训提取参训人姓名
    if state.safety_training_info and state.safety_training_info.get("trainee_name"):
        name_list.append(state.safety_training_info.get("trainee_name"))
    
    # 从保密协议提取乙方姓名
    if state.nda_info and state.nda_info.get("party_b"):
        name_list.append(state.nda_info.get("party_b"))
    
    # 从驻场管理提取员工姓名
    if state.onsite_management_info and state.onsite_management_info.get("employee_name"):
        name_list.append(state.onsite_management_info.get("employee_name"))
    
    # 检查姓名一致性
    name_consistency: bool = True
    if len(name_list) > 1:
        # 去除空值和重复值
        unique_names: List[str] = [name for name in name_list if name]
        if len(unique_names) > 1:
            # 检查所有姓名是否一致（允许一些常见变体）
            # 简化处理：直接检查是否完全相同
            if len(set(unique_names)) > 1:
                name_consistency = False
    
    audit_data["name_consistency"] = name_consistency
    audit_data["extracted_names"] = name_list
    
    # ===== 9. 最高学位信息 =====
    audit_data["highest_degree"] = highest_degree
    
    return AggregateDataOutput(audit_data=audit_data)