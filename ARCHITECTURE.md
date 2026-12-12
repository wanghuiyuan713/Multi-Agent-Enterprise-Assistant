# 系统架构

```mermaid
flowchart TD
    U[用户问题] --> P[主管 Agent：任务拆分]
    P --> R[知识检索 Agent]
    K[企业文档 PDF/DOCX/TXT/MD] --> X[文本提取与切分]
    X --> E[Embedding 向量化]
    E --> V[(ChromaDB)]
    R --> V
    V --> A[业务分析 Agent]
    A --> S[方案设计 Agent]
    S --> Q[质量审核 Agent]
    Q --> F[主管 Agent：最终汇总]
    F --> UI[Streamlit 展示]
    UI --> DB[(SQLite 历史记录)]
```

## 模块职责

- config：环境变量和路径配置。
- llm：DeepSeek API 客户端封装。
- knowledge_base：文件解析、文本切分、Embedding 和向量检索。
- agents：Agent 角色提示词、上下文传递与工作流编排。
- evaluation：回答质量评测。
- database：对话和文档元数据持久化。
- main：Streamlit 页面和用户交互。
