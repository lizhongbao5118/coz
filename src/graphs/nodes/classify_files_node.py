# 文件分类与校验节点
import re
import logging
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
    1. 从File对象的url字段提取真实文件名（去除URL参数和签名）
    2. 根据文件名关键词识别8类文档
    3. 校验必交文件是否齐全
    4. 区分图片类和PDF类文件
    5. 输出标准化文件映射
    """
    ctx = runtime.context
    logger = logging.getLogger(__name__)
    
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
        
        # 记录原始URL用于调试
        logger.info(f"处理文件URL: {file_url}")
        
        # 去除URL查询参数（?后面的部分）
        clean_url: str = file_url.split("?")[0]
        
        # 处理不同格式的URL/路径，提取文件名
        if "/" in clean_url:
            file_name: str = clean_url.split("/")[-1]
        elif "\\" in clean_url:
            file_name: str = clean_url.split("\\")[-1]
        else:
            file_name: str = clean_url
        
        # URL解码（处理可能的编码字符）
        # 例如：%E8%BA%AB%E4%BB%BD%E8%AF%81 -> 身份证
        try:
            from urllib.parse import unquote
            file_name = unquote(file_name)
        except Exception as e:
            logger.warning(f"URL解码失败: {e}, 使用原始文件名")
        
        # 记录提取的文件名用于调试
        logger.info(f"提取的文件名: {file_name}")
        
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
                    logger.info(f"匹配到关键词 '{keyword}'，识别为 '{doc_type}'")
                    break
            if detected_type:
                break
        
        # 如果没有识别出类型，尝试使用File对象的file_type字段辅助判断
        if not detected_type:
            # 根据文件扩展名进行默认分类（应急策略）
            if file_ext in image_extensions:
                # 图片类型文件，可能是身份证或毕业证
                # 尝试从URL路径的其他部分提取关键词
                # 例如：https://xxx.com/身份证/abc.jpg -> 可能包含"身份证"
                path_parts = clean_url.split("/")
                for part in path_parts:
                    part_lower = part.lower()
                    for doc_type, keywords in doc_type_keywords.items():
                        for keyword in keywords:
                            if keyword.lower() in part_lower and doc_type in ["身份证", "毕业证书"]:
                                detected_type = doc_type
                                logger.info(f"从路径部分 '{part}' 匹配到关键词，识别为 '{doc_type}'")
                                break
                        if detected_type:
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
            logger.info(f"成功识别文件: {file_name} -> {detected_type} ({file_category})")
        else:
            # 未识别出类型，记录警告
            logger.warning(f"未能识别文件类型: {file_name}, 扩展名: {file_ext}")
    
    # 校验必交文档是否齐全
    missing_docs: List[str] = []
    for required_doc in required_docs:
        if required_doc not in file_mapping:
            missing_docs.append(required_doc)
    
    # 生成错误消息
    error_message: str = ""
    if missing_docs:
        error_message = f"缺失必交文档：{', '.join(missing_docs)}"
        logger.warning(f"文件分类完成，缺失文档：{missing_docs}")
    else:
        logger.info(f"文件分类完成，所有必交文档齐全，共识别 {len(detected_doc_types)} 个文件")
    
    # 记录识别结果摘要
    logger.info(f"文件映射结果: {list(file_mapping.keys())}")
    
    return ClassifyFilesOutput(
        file_mapping=file_mapping,
        missing_docs=missing_docs,
        error_message=error_message
    )