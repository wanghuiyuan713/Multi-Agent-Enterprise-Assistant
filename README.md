# 企业 Multi-Agent 智能解决方案平台

面向企业业务资料分析与方案生成场景的 Multi-Agent 应用原型。项目采用顺序式 Agent 编排，将任务规划、知识检索、业务分析、方案设计和质量审核拆分为独立角色，并通过 Streamlit 展示流程。

> 当前版本定位为学习与验证原型，不是可直接部署的生产系统。真实 DeepSeek API 调用及完整端到端 Agent 流程尚未完成验证。

## 核心功能

- **任务编排**：主管 Agent 负责拆分任务、组织执行顺序并汇总结果。
- **知识检索**：支持 PDF、DOCX、TXT、Markdown 文档解析、切分和本地知识库检索。
- **业务分析**：围绕用户需求整理背景、问题和信息缺口。
- **方案设计**：输出建议步骤、潜在风险和验收标准。
- **质量审核**：从证据支持度、完整性、可执行性及幻觉风险等维度检查输出。
- **运行记录**：使用 SQLite 保存对话和文档相关记录。
- **可视化界面**：通过 Streamlit 展示业务协作、知识库管理、运行历史和项目说明。

## 技术栈

Python、Streamlit、DeepSeek API（配置接口预留）、ChromaDB、Sentence Transformers、SQLite、PyPDF、python-docx、pytest。

## 项目结构

```text
Multi-Agent-Enterprise-Assistant/
├── app/
│   ├── config.py
│   ├── database.py
│   ├── llm.py
│   ├── knowledge_base.py
│   ├── agents.py
│   ├── evaluation.py
│   └── main.py
├── tests/
│   └── test_split_text.py
├── .env.example
├── .gitignore
├── requirements.txt
├── ARCHITECTURE.md
└── README.md
```

## 工作流程设计

用户问题 → 主管规划 → 知识检索 → 业务分析 → 方案设计 → 质量审核 → 主管汇总。

各 Agent 按顺序执行，通过上下文传递前序结果；当前设计属于顺序式工作流，不是并行多 Agent，也不包含自主循环规划。

## RAG 流程设计

文档上传 → 文本提取 → 文本切分 → Sentence Transformers 向量化 → ChromaDB 持久化 → 查询向量化 → 相似片段检索 → 将检索证据传入后续处理流程。

## 本地运行

建议使用 Python 3.10–3.12。

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

在 `.env` 中按需配置：

```ini
DEEPSEEK_API_KEY=your_api_key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat
EMBEDDING_MODEL=BAAI/bge-small-zh-v1.5
```

启动：

```powershell
streamlit run app/main.py
```

运行基础测试：

```powershell
pytest -q
```

基础文本切分测试不需要调用外部模型 API。首次使用向量检索时，Sentence Transformers 可能需要下载 Embedding 模型。

## 当前验证情况与限制

- 已完成 Streamlit 页面搭建、SQLite 初始化及核心模块导入检查。
- 已完成 2 项基础文本切分测试。
- 已验证 Streamlit 服务能够启动并返回 HTTP 200。
- 当前未配置 DeepSeek API Key，因此真实模型调用和完整多 Agent 端到端流程尚未验证。
- 首次向量检索所需 Embedding 模型下载及真实知识库检索效果仍需进一步验证。
- 质量评测属于原型功能，不代表经过标注数据集验证的客观准确率。
- 当前未实现生产级权限控制、密钥托管、数据脱敏、限流和高可用能力，不应直接处理企业敏感数据。

## 安全说明

不要提交真实 `.env`、API Key、个人文档、数据库文件、向量数据库目录或虚拟环境。仓库仅保留 `.env.example` 作为配置模板。
