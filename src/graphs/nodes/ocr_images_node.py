# 图片OCR识别节点
import os
import json
from typing import Dict, Any
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage
from graphs.state import OCRImagesInput, OCRImagesOutput


def ocr_images_node(
    state: OCRImagesInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> OCRImagesOutput:
    """
    title: 图片OCR识别
    desc: 使用多模态大模型识别身份证和毕业证书图片中的文字信息
    integrations: 大语言模型(多模态)
    
    处理逻辑：
    1. 从文件映射中提取身份证和毕业证书图片
    2. 调用多模态LLM进行OCR识别
    3. 解析JSON结果并输出结构化信息
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file_path = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects"),
        config.get("config", {}).get("metadata", {}).get("llm_cfg", "config/ocr_images_llm_cfg.json")
    )
    
    with open(cfg_file_path, 'r', encoding='utf-8') as fd:
        llm_config_dict: Dict[str, Any] = json.load(fd)
    
    # 提取配置参数
    model_config: Dict[str, Any] = llm_config_dict.get("config", {})
    sp: str = llm_config_dict.get("sp", "")
    up_template: str = llm_config_dict.get("up", "")
    
    # 初始化LLM客户端
    client = LLMClient(ctx=ctx)
    
    # 初始化结果字典
    id_card_info: Dict[str, Any] = {}
    graduation_cert_info: Dict[str, Any] = {}
    
    # 识别身份证图片
    if "身份证" in state.file_mapping:
        id_card_files = state.file_mapping["身份证"]
        if id_card_files and len(id_card_files) > 0:
            # 取第一个身份证文件
            id_card_file = id_card_files[0]
            image_url = id_card_file.get("file_url", "")
            
            if image_url:
                # 渲染用户提示词
                up_tpl = Template(up_template)
                user_prompt = up_tpl.render({"doc_type": "身份证"})
                
                # 构造消息内容（文本+图片）
                message_content = [
                    {"type": "text", "text": user_prompt},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
                
                # 调用多模态LLM
                response = client.invoke(
                    messages=[HumanMessage(content=message_content)],
                    model=model_config.get("model", "doubao-seed-1-8-251228"),
                    temperature=model_config.get("temperature", 0.1),
                    max_completion_tokens=model_config.get("max_completion_tokens", 4096)
                )
                
                # 解析响应内容
                response_content = response.content
                if isinstance(response_content, str):
                    # 尝试解析JSON
                    try:
                        # 清理可能的markdown标记
                        json_str = response_content.strip()
                        if json_str.startswith("```json"):
                            json_str = json_str[7:]
                        if json_str.endswith("```"):
                            json_str = json_str[:-3]
                        json_str = json_str.strip()
                        
                        id_card_info = json.loads(json_str)
                    except json.JSONDecodeError:
                        # 如果无法解析JSON，记录原始文本
                        id_card_info = {"raw_text": response_content, "parse_error": True}
                elif isinstance(response_content, list):
                    # 处理list类型的响应
                    text_parts = []
                    for item in response_content:
                        if isinstance(item, dict) and item.get("type") == "text":
                            text_parts.append(item.get("text", ""))
                    combined_text = " ".join(text_parts)
                    try:
                        id_card_info = json.loads(combined_text.strip())
                    except json.JSONDecodeError:
                        id_card_info = {"raw_text": combined_text, "parse_error": True}
    
    # 识别毕业证书图片
    if "毕业证书" in state.file_mapping:
        graduation_files = state.file_mapping["毕业证书"]
        if graduation_files and len(graduation_files) > 0:
            # 取第一个毕业证书文件
            graduation_file = graduation_files[0]
            image_url = graduation_file.get("file_url", "")
            
            if image_url:
                # 渲染用户提示词
                up_tpl = Template(up_template)
                user_prompt = up_tpl.render({"doc_type": "毕业证书"})
                
                # 构造消息内容
                message_content = [
                    {"type": "text", "text": user_prompt},
                    {"type": "image_url", "image_url": {"url": image_url}}
                ]
                
                # 调用多模态LLM
                response = client.invoke(
                    messages=[HumanMessage(content=message_content)],
                    model=model_config.get("model", "doubao-seed-1-8-251228"),
                    temperature=model_config.get("temperature", 0.1),
                    max_completion_tokens=model_config.get("max_completion_tokens", 4096)
                )
                
                # 解析响应内容
                response_content = response.content
                if isinstance(response_content, str):
                    try:
                        json_str = response_content.strip()
                        if json_str.startswith("```json"):
                            json_str = json_str[7:]
                        if json_str.endswith("```"):
                            json_str = json_str[:-3]
                        json_str = json_str.strip()
                        
                        graduation_cert_info = json.loads(json_str)
                    except json.JSONDecodeError:
                        graduation_cert_info = {"raw_text": response_content, "parse_error": True}
                elif isinstance(response_content, list):
                    text_parts = []
                    for item in response_content:
                        if isinstance(item, dict) and item.get("type") == "text":
                            text_parts.append(item.get("text", ""))
                    combined_text = " ".join(text_parts)
                    try:
                        graduation_cert_info = json.loads(combined_text.strip())
                    except json.JSONDecodeError:
                        graduation_cert_info = {"raw_text": combined_text, "parse_error": True}
    
    return OCRImagesOutput(
        id_card_info=id_card_info,
        graduation_cert_info=graduation_cert_info
    )