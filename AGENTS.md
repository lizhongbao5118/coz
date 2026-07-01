# 外包资料审计智能体

## 项目概述
- **名称**: 外包资料审计智能体
- **功能**: 自动解析外包人员入职资料包，提取结构化数据，执行8条审计规则，生成Excel审计报告

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| classify_files | `nodes/classify_files_node.py` | task | 文件分类与校验 | - | - |
| ocr_images | `nodes/ocr_images_node.py` | agent | 图片OCR识别（身份证、毕业证） | - | `config/ocr_images_llm_cfg.json` |
| extract_pdf_text | `nodes/extract_pdf_text_node.py` | task | PDF文本提取 | - | - |
| extract_resume | `nodes/extract_resume_node.py` | agent | 简历信息抽取 | - | `config/extract_resume_llm_cfg.json` |
| extract_interview | `nodes/extract_interview_node.py` | agent | 面试评价信息抽取 | - | `config/extract_interview_llm_cfg.json` |
| extract_approval | `nodes/extract_approval_node.py` | agent | 录用审批信息抽取 | - | `config/extract_approval_llm_cfg.json` |
| extract_safety_training | `nodes/extract_safety_training_node.py` | agent | 安全培训信息抽取 | - | `config/extract_safety_training_llm_cfg.json` |
| extract_nda | `nodes/extract_nda_node.py` | agent | 保密协议信息抽取 | - | `config/extract_nda_llm_cfg.json` |
| extract_onsite_management | `nodes/extract_onsite_management_node.py` | agent | 驻场管理信息抽取 | - | `config/extract_onsite_management_llm_cfg.json` |
| aggregate_data | `nodes/aggregate_data_node.py` | task | 结构化数据汇总 | - | - |
| audit_rules | `nodes/audit_rules_node.py` | task | 审计规则推理（8条规则） | - | - |
| generate_conclusion | `nodes/generate_conclusion_node.py` | agent | 审计结论生成 | - | `config/generate_conclusion_llm_cfg.json` |
| generate_excel_report | `nodes/generate_excel_report_node.py` | task | Excel报告生成 | - | - |

**类型说明**: task(代码节点) / agent(大模型节点)

## 工作流架构

### 数据流转
1. **classify_files**: 接收文件列表 → 分类文件 → 输出文件映射
2. **ocr_images**: 处理图片文件（身份证、毕业证） → 输出OCR识别结果
3. **extract_pdf_text**: 处理PDF文件 → 输出PDF文本内容
4. **6个信息抽取节点（并行）**: 从PDF文本中提取结构化信息
5. **aggregate_data**: 合并所有提取结果 → 生成统一审计数据
6. **audit_rules**: 执行8条审计规则 → 输出审计结果
7. **generate_conclusion**: 基于审计结果生成自然语言结论
8. **generate_excel_report**: 生成Excel审计报告

### 并行节点
OCR识别和PDF文本提取节点并行执行，完成后6个信息抽取节点并行执行

## 配置文件清单
| 配置文件 | 对应节点 | 用途 |
|---------|---------|------|
| `ocr_images_llm_cfg.json` | ocr_images | 图片OCR识别模型配置 |
| `extract_resume_llm_cfg.json` | extract_resume | 简历信息抽取模型配置 |
| `extract_interview_llm_cfg.json` | extract_interview | 面试评价抽取模型配置 |
| `extract_approval_llm_cfg.json` | extract_approval | 录用审批抽取模型配置 |
| `extract_safety_training_llm_cfg.json` | extract_safety_training | 安全培训抽取模型配置 |
| `extract_nda_llm_cfg.json` | extract_nda | 保密协议抽取模型配置 |
| `extract_onsite_management_llm_cfg.json` | extract_onsite_management | 驻场管理抽取模型配置 |
| `generate_conclusion_llm_cfg.json` | generate_conclusion | 审计结论生成模型配置 |

## 技能使用
- **节点 `ocr_images`**: 使用LLM技能（多模态视觉模型）
- **节点 `extract_*` (6个节点)**: 使用LLM技能（文本理解与结构化抽取）
- **节点 `generate_conclusion`**: 使用LLM技能（自然语言生成）
- **节点 `extract_pdf_text`**: 使用Fetch URL技能（PDF文本提取）
- **节点 `generate_excel_report`**: 使用文档生成技能（Excel生成）

## 审计规则
1. 学位是否本科及以上
2. 工作时间是否3年以上
3. 是否有内部入职流程且流程完整
4. 保密培训要求是否签字
5. 面试结果是否通过
6. 面试是否2人及以上且总分≥12分
7. 入职审批签字齐全且有部门负责人签字
8. 岗位名称是否匹配

## 输出产物
- **审计结论摘要**: 自然语言文本
- **Excel审计报告**: 包含3个Sheet（审计结论汇总、结构化数据明细、异常与整改建议）