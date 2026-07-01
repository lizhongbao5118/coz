# PDF文本提取节点
import os
import json
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk.fetch import FetchClient
from graphs.state import ExtractPDFTextInput, ExtractPDFTextOutput


def extract_pdf_text_node(
    state: ExtractPDFTextInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ExtractPDFTextOutput:
    """
    title: PDF文本提取
    desc: 使用FetchClient提取PDF文档的文本内容，支持多种文档类型
    
    处理逻辑：
    1. 从file_mapping中识别PDF类型文档
    2. 对每个PDF文件调用FetchClient提取文本
    3. 将提取结果存储到pdf_texts字典中
    4. 处理提取失败的情况，返回空文本而不是报错
    """
    ctx = runtime.context
    
    # 初始化结果字典
    pdf_texts: Dict[str, str] = {}
    
    # PDF文档类型列表（6类）
    pdf_doc_types: List[str] = [
        "简历", "面试评价表", "录用审批表",
        "安全培训记录", "保密协议", "驻场员工管理"
    ]
    
    # 初始化FetchClient
    try:
        client = FetchClient(ctx=ctx)
    except Exception as e:
        # 如果初始化失败，返回空的pdf_texts
        return ExtractPDFTextOutput(pdf_texts=pdf_texts)
    
    # 遍历每种PDF文档类型
    for doc_type in pdf_doc_types:
        # 检查是否有该类型的PDF文件
        if doc_type in state.file_mapping:
            doc_files = state.file_mapping[doc_type]
            
            # 处理每个PDF文件（可能有多个）
            all_texts: List[str] = []
            
            for doc_file in doc_files:
                # 获取文件URL和类型
                file_url: str = doc_file.get("file_url", "")
                file_type: str = doc_file.get("file_type", "")
                
                # 只处理PDF类型文件
                if file_type != "pdf" or not file_url:
                    continue
                
                # 使用FetchClient提取文本
                try:
                    response = client.fetch(url=file_url)
                    
                    # 检查响应状态（0表示成功）
                    if response.status_code == 0:
                        # 正确提取文本内容（只提取text类型的item）
                        text_content = "\n".join(
                            item.text for item in response.content 
                            if item.type == "text" and hasattr(item, 'text')
                        )
                        
                        if text_content:
                            all_texts.append(text_content)
                    else:
                        # 提取失败，记录错误但不中断流程
                        all_texts.append(f"[提取失败: {response.status_message}]")
                        
                except Exception as e:
                    # 发生异常时，记录错误但不中断流程
                    all_texts.append(f"[提取异常: {str(e)}]")
            
            # 合并该类型的所有文件文本
            if all_texts:
                pdf_texts[doc_type] = "\n\n".join(all_texts)
    
    return ExtractPDFTextOutput(pdf_texts=pdf_texts)