# PDF文本提取节点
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
    desc: 从PDF文件中提取文本内容，用于后续信息抽取
    integrations: Fetch URL
    
    处理逻辑：
    1. 从文件映射中提取所有PDF类型的文档
    2. 使用FetchClient提取PDF文本
    3. 合并所有文本内容到一个字典中
    """
    ctx = runtime.context
    
    # 初始化Fetch客户端
    fetch_client = FetchClient(ctx=ctx)
    
    # 初始化PDF文本字典
    pdf_texts: Dict[str, str] = {}
    
    # PDF文档类型列表（除了身份证和毕业证书）
    pdf_doc_types: list = [
        "简历", "面试评价表", "录用审批表",
        "安全培训记录", "保密协议", "驻场员工管理"
    ]
    
    # 遍历所有PDF文档类型
    for doc_type in pdf_doc_types:
        if doc_type in state.file_mapping:
            doc_files: List[Dict[str, Any]] = state.file_mapping[doc_type]
            
            # 提取该类型的所有PDF文件文本
            text_parts: List[str] = []
            for doc_file in doc_files:
                file_url: str = doc_file.get("file_url", "")
                file_type: str = doc_file.get("file_type", "")
                
                # 只处理PDF类型文件
                if file_url and file_type == "pdf":
                    try:
                        # 调用FetchClient提取PDF内容
                        fetch_response = fetch_client.fetch(url=file_url)
                        
                        # 提取文本内容
                        if fetch_response.status_code == 0:
                            for item in fetch_response.content:
                                if item.type == "text":
                                    text_parts.append(item.text)
                    except Exception as e:
                        # 错误处理：记录错误信息
                        text_parts.append(f"[PDF提取失败: {str(e)}]")
            
            # 合并该文档类型的所有文本
            if text_parts:
                pdf_texts[doc_type] = "\n".join(text_parts)
    
    return ExtractPDFTextOutput(pdf_texts=pdf_texts)