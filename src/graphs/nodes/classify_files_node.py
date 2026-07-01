# 文件分类与校验节点
import re
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import ClassifyFilesInput, ClassifyFilesOutput


def classify_files_node(
    state: ClassifyFilesInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ClassifyFilesOutput:
    """
    title: 文件分类与校验
    desc: 根据文件名识别文档类型，校验必交文件是否齐全，生成文件映射表
    
    处理逻辑：
    1. 根据文件名关键词识别8类文档
    2. 校验必交文件是否齐全
    3. 区分图片类和PDF类文件
    4. 输出标准化文件映射
    """
    ctx = runtime.context
    
    # 文档类型识别规则：文档类型 -> 关键词列表
    doc_type_keywords: Dict[str, List[str]] = {
        "身份证": ["身份证", "idcard", "ID", "id"],
        "简历": ["简历", "resume", "cv"],
        "毕业证书": ["毕业证", "学历", "graduation", "学位"],
        "面试评价表": ["面试评价", "interview", "面试"],
        "录用审批表": ["录用审批", "入职审批", "approval"],
        "安全培训记录": ["安全培训", "安全", "safety", "培训"],
        "保密协议": ["保密协议", "NDA", "保密"],
        "驻场员工管理": ["驻场", "onsite", "驻场管理"]
    }
    
    # 图片类型判断：文件后缀列表
    image_extensions: List[str] = ["jpg", "jpeg", "png", "bmp", "gif"]
    
    # PDF类型判断
    pdf_extensions: List[str] = ["pdf"]
    
    # 必交文档清单
    required_docs: List[str] = [
        "身份证", "简历", "毕业证书", "面试评价表",
        "录用审批表", "安全培训记录", "保密协议", "驻场员工管理"
    ]
    
    # 初始化文件映射
    file_mapping: Dict[str, List[Dict[str, Any]]] = {}
    detected_doc_types: List[str] = []
    
    # 遍历所有文件进行分类
    for file_obj in state.files:
        # 从url中提取文件名（更稳健的处理）
        file_url: str = file_obj.url
        # 处理不同格式的URL/路径
        if "/" in file_url:
            file_name: str = file_url.split("/")[-1]
        elif "\\" in file_url:
            file_name: str = file_url.split("\\")[-1]
        else:
            file_name: str = file_url
        
        file_name_lower: str = file_name.lower()
        
        # 获取文件扩展名
        file_ext: str = ""
        if "." in file_name:
            file_ext = file_name.split(".")[-1].lower()
        
        # 识别文档类型
        detected_type: str = ""
        for doc_type, keywords in doc_type_keywords.items():
            # 检查文件名是否包含关键词
            for keyword in keywords:
                if keyword.lower() in file_name_lower:
                    detected_type = doc_type
                    break
            if detected_type:
                break
        
        # 如果识别出类型，添加到映射
        if detected_type:
            # 判断文件类型（图片/PDF）
            file_category: str = "unknown"
            if file_ext in image_extensions:
                file_category = "image"
            elif file_ext in pdf_extensions:
                file_category = "pdf"
            
            # 构建文件信息
            file_info: Dict[str, Any] = {
                "file_name": file_name,
                "file_type": file_category,
                "file_url": file_obj.url,
                "file_ext": file_ext
            }
            
            # 添加到映射（同类型可能有多个文件，使用列表）
            if detected_type not in file_mapping:
                file_mapping[detected_type] = []
            file_mapping[detected_type].append(file_info)
            
            detected_doc_types.append(detected_type)
    
    # 校验必交文档是否齐全
    missing_docs: List[str] = []
    for required_doc in required_docs:
        if required_doc not in file_mapping:
            missing_docs.append(required_doc)
    
    # 生成错误消息
    error_message: str = ""
    if missing_docs:
        error_message = f"缺失必交文档：{', '.join(missing_docs)}"
    
    # 记录日志
    if missing_docs:
        # 仅记录到标准日志，不打印
        import logging
        logger = logging.getLogger(__name__)
        logger.warning(f"文件分类完成，检测到缺失文档：{missing_docs}")
    
    return ClassifyFilesOutput(
        file_mapping=file_mapping,
        missing_docs=missing_docs,
        error_message=error_message
    )