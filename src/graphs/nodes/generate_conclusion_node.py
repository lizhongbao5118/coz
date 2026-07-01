# 审计结论生成节点
import os
import json
from typing import Dict, Any, List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage
from graphs.state import GenerateConclusionInput, GenerateConclusionOutput


def generate_conclusion_node(
    state: GenerateConclusionInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> GenerateConclusionOutput:
    """
    title: 审计结论生成
    desc: 基于审计规则检查结果生成自然语言的审计结论摘要
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file_path = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects"),
        config.get("config", {}).get("metadata", {}).get("llm_cfg", "config/generate_conclusion_llm_cfg.json")
    )
    
    with open(cfg_file_path, 'r', encoding='utf-8') as fd:
        llm_config_dict: Dict[str, Any] = json.load(fd)
    
    model_config: Dict[str, Any] = llm_config_dict.get("config", {})
    sp: str = llm_config_dict.get("sp", "")
    up_template: str = llm_config_dict.get("up", "")
    
    # 将审计结果转换为文本描述
    audit_results_text: str = ""
    for i, result in enumerate(state.audit_results, 1):
        check_item: str = result.get("check_item", "")
        passed: bool = result.get("passed", False)
        detail: str = result.get("detail", "")
        risk_level: str = result.get("risk_level", "")
        
        status: str = "✓ 通过" if passed else "✗ 未通过"
        audit_results_text += f"{i}. {check_item}: {status}\n"
        audit_results_text += f"   - {detail}\n"
        audit_results_text += f"   - 风险等级: {risk_level}\n\n"
    
    # 渲染用户提示词
    up_tpl = Template(up_template)
    user_prompt = up_tpl.render({
        "overall_result": state.overall_result,
        "audit_results_text": audit_results_text
    })
    
    # 初始化LLM客户端
    client = LLMClient(ctx=ctx)
    
    # 调用LLM
    response = client.invoke(
        messages=[HumanMessage(content=user_prompt)],
        model=model_config.get("model", "doubao-seed-1-8-251228"),
        temperature=model_config.get("temperature", 0.3),
        max_completion_tokens=model_config.get("max_completion_tokens", 2048)
    )
    
    # 提取响应文本
    response_content = response.content
    audit_conclusion: str = ""
    
    if isinstance(response_content, str):
        audit_conclusion = response_content
    elif isinstance(response_content, list):
        text_parts: List[str] = []
        for item in response_content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        audit_conclusion = " ".join(text_parts)
    
    return GenerateConclusionOutput(audit_conclusion=audit_conclusion)