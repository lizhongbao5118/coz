# 驻场管理信息抽取节点
import os
import json
from typing import Dict, Any, List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk.llm import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import ExtractOnsiteManagementInput, ExtractOnsiteManagementOutput


def extract_onsite_management_node(
    state: ExtractOnsiteManagementInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ExtractOnsiteManagementOutput:
    """
    title: 驻场管理信息抽取
    desc: 从驻场员工管理PDF文本中提取结构化信息，包括员工信息、驻场信息、流程记录等
    integrations: 大语言模型
    """
    ctx: Context = runtime.context
    
    # 从pdf_texts中提取驻场员工管理文本
    onsite_management_text: str = state.pdf_texts.get("驻场员工管理", "")
    
    if not onsite_management_text:
        return ExtractOnsiteManagementOutput(onsite_management_info={})
    
    # 读取LLM配置
    cfg_file: str = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), config["metadata"]["llm_cfg"])
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl: Template = Template(up)
    user_prompt_content: str = up_tpl.render({"onsite_management_text": onsite_management_text})
    
    # 初始化LLM客户端
    llm_client: LLMClient = LLMClient(ctx=ctx)
    
    # 构建消息列表
    messages: List[Any] = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt_content)
    ]
    
    # 调用LLM进行信息抽取
    try:
        resp: Any = llm_client.invoke(
            messages=messages,
            model=llm_config.get("model", "doubao-seed-1-8-251228"),
            temperature=llm_config.get("temperature", 0.0),
            max_completion_tokens=llm_config.get("max_completion_tokens", 2000)
        )
        
        # 解析返回结果
        result_text: str = resp.content if isinstance(resp.content, str) else str(resp.content)
        
        # 尝试解析JSON
        try:
            onsite_management_info: Dict[str, Any] = json.loads(result_text)
        except json.JSONDecodeError:
            onsite_management_info: Dict[str, Any] = {"raw_text": result_text}
        
        return ExtractOnsiteManagementOutput(onsite_management_info=onsite_management_info)
        
    except Exception as e:
        return ExtractOnsiteManagementOutput(onsite_management_info={})