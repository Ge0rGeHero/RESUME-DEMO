# JD 岗位搜索与简历分析系统

基于 RAG（检索增强生成）的职位搜索与简历优化系统。通过爬取招聘网站职位描述，使用 LLM 提取结构化信息并生成向量存储，实现智能职位匹配与简历分析。

## 功能特性

### 职位数据处理
- 🌐 **爬虫抓取**：使用 Playwright 爬取智联招聘等网站的职位描述
- 🤖 **智能解析**：通过 LLM 提取职位关键信息（技能、薪资、经验要求等）
- 🔍 **向量检索**：基于 BGE 嵌入模型的语义搜索
- 💾 **向量存储**：使用 Qdrant 向量数据库高效存储与检索

### 简历分析
- 📄 **PDF 解析**：提取简历文本内容
- 🏗️ **结构化提取**：识别技能、经验、教育背景、项目经历
- 🎯 **智能匹配**：检索最匹配的职位并分析匹配度
- 📊 **综合评分**：多维度评估简历质量（0-100 分，S/A/B/C/D 等级）
- ✨ **优化建议**：生成针对性的改进建议
- 📝 **简历生成**：使用 STAR 方法生成优化版简历
- 📋 **分析报告**：输出完整的 Markdown 分析报告

## 快速开始

### 环境要求

- Python 3.8+
- pip

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置

1. **配置 LLM API**（豆包 API）

创建 `.env` 文件并添加：

```env
ARK_API_KEY=your_doubao_api_key_here
```

2. **配置爬虫认证**（可选）

如需使用职位数据爬取功能，创建 `auth.json` 文件，包含智联招聘的登录 session 信息。

## 使用指南

### 一、职位数据处理流程

#### 1. 爬取职位描述

```bash
python catch_jd.py
```

- 从智联招聘网站爬取职位数据
- 原始数据保存在 `jd/` 目录

#### 2. 处理数据并生成向量

```bash
python embedding.py
```

- 使用豆包 LLM 提取职位结构化信息
- 使用 BGE-small-zh 模型生成嵌入向量
- 处理后数据保存在 `output_data/` 目录

#### 3. 导入向量数据库

```bash
python import_data.py
```

- 将处理后的职位数据导入 Qdrant 向量数据库
- 向量数据存储在 `rag_database/` 目录

#### 4. 搜索职位

```bash
python index.py
```

- 交互式职位搜索界面
- 输入关键词或技能，系统返回最匹配的职位

### 二、简历分析流程

```bash
python resume_analyzer.py <resume.pdf>
```

该命令会自动执行以下步骤：

1. **PDF 解析**：提取简历文本内容
2. **简历结构化**：提取技能、经验、教育、项目信息
3. **职位匹配**：在向量数据库中检索匹配的职位
4. **匹配分析**：分析技能、经验、教育、软技能匹配度
5. **简历评分**：生成综合评分和等级
6. **优化建议**：提供针对性的改进建议
7. **简历生成**：生成优化版简历
8. **报告生成**：输出完整的 Markdown 分析报告

#### 单独运行各模块

```bash
# 仅解析 PDF
python pdf_parser.py <resume.pdf>

# 仅结构化简历
python resume_parser.py <resume_text.txt>

# 仅职位匹配
python job_matcher.py <resume_structured.json>
```

## 项目结构

```
my-first-project/
├── .env                    # 环境变量配置（LLM API Key）
├── auth.json              # 爬虫认证信息（可选）
├── requirements.txt       # Python 依赖
│
├── catch_jd.py           # 职位描述爬虫
├── embedding.py          # LLM 处理与向量生成
├── import_data.py        # 导入 Qdrant 向量数据库
├── index.py              # 职位搜索入口
│
├── resume_analyzer.py     # 简历分析主程序
├── pdf_parser.py         # PDF 解析器
├── resume_parser.py       # 简历结构化
├── job_matcher.py         # 职位匹配
├── match_analyzer.py      # 匹配分析
├── resume_scorer.py       # 简历评分
├── optimizer.py           # 优化建议生成
├── resume_generator.py     # 简历生成
├── report_generator.py    # 报告生成
│
├── jd/                    # 原始职位数据
├── output_data/           # 处理后的职位数据
├── rag_database/          # Qdrant 向量数据库
└── results/               # 分析结果
```

## 技术架构

### 核心技术栈

- **Web 爬虫**：Playwright + Firefox
- **LLM**：豆包 API（doubao-seed-2.0-code）通过 OpenAI SDK
- **嵌入模型**：BAAI/bge-small-zh-v1.5（中文向量模型）
- **向量数据库**：Qdrant（本地模式）
- **距离度量**：余弦相似度（COSINE）

### 数据流程

#### 职位数据处理
```
招聘网站 → Playwright爬取 → raw_json → LLM提取 → 结构化数据 → BGE嵌入 → 向量化 → Qdrant存储
```

#### 简历分析
```
简历PDF → PDF解析 → 文本提取 → LLM结构化 → 简历结构数据 → 向量检索 → 职位匹配 → 多维度分析 → 评分报告
```

### 数据结构

**原始职位数据** (`jd/`)：
```json
{
  "job_name": "职位名称",
  "title_raw": "原始标题",
  "basic_info": "基本信息",
  "detail_content": "详细描述",
  "scraped_at": "爬取时间"
}
```

**处理后的职位数据** (`output_data/`)：
```json
{
  "job_title": "职位标题",
  "city": "城市",
  "salary_range": "薪资范围",
  "hard_skills": ["技能1", "技能2"],
  "soft_skills": ["软技能1", "软技能2"],
  "experience_years": "经验要求",
  "education": "学历要求",
  "scenarios": ["场景1", "场景2"],
  "embedding": [向量数据]
}
```

## 配置说明

### 环境变量

| 变量名 | 说明 | 必需 |
|--------|------|------|
| ARK_API_KEY | 豆包 API 密钥 | 是 |

### 向量数据库配置

- 集合名称：`job_positions`
- 批次大小：50 条记录/次
- 距离度量：余弦相似度
- 向量维度：512（BGE-small-zh）

## 常见问题

### Q: 爬虫无法获取职位数据？

A: 请检查 `auth.json` 文件是否正确配置了智联招聘的登录 session 信息。session 可能会过期，需要重新获取。

### Q: LLM 调用失败？

A: 请检查：
1. `.env` 文件中的 `ARK_API_KEY` 是否正确
2. 网络连接是否正常
3. API 配额是否充足

### Q: 向量检索结果不理想？

A: 可能原因：
1. 职位数据量不足（建议爬取更多职位数据）
2. 搜索关键词不够具体
3. 嵌入模型未正确加载

### Q: 简历分析评分偏低？

A: 系统基于已导入的职位数据进行匹配评估。建议：
1. 确保向量数据库中有足够的职位数据
2. 查看分析报告中的具体匹配维度
3. 根据优化建议改进简历

## 开发指南

### 代码质量检查

```bash
# 使用 ruff 进行代码检查
python -m ruff check .

# 自动修复格式问题
python -m ruff check --fix .

# 格式化代码
python -m ruff format .
```

### 测试

```bash
# 快速测试
python test.py

# 使用 pytest
pytest
```

### 重要编码规范

- 文件 I/O 始终使用 UTF-8 编码
- 保存 JSON 时设置 `ensure_ascii=False`
- LLM 调用使用低温度（`0.1`）确保稳定性
- 处理 LLM 响应时注意去除 Markdown 代码块标记

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！
