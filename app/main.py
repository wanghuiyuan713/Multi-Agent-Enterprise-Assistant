import streamlit as st
from app.config import settings
from app.database import init_db, save_conversation, save_document, list_documents, list_conversations
from app.knowledge_base import add_document
from app.agents import MultiAgentSystem
from app.evaluation import evaluate_answer
from app.llm import ModelError

st.set_page_config(page_title="企业 Multi-Agent 智能解决方案平台", page_icon="🤖", layout="wide")
init_db()

st.title("企业 Multi-Agent 智能解决方案平台")
st.caption("多智能体协作 · RAG知识库 · 方案生成 · 质量评测")

with st.sidebar:
    st.header("模型配置")
    st.write(f"模型：{settings.model}")
    st.write(f"API地址：{settings.base_url}")
    st.write("API Key：" + ("已配置" if settings.api_key else "未配置"))
    if not settings.api_key:
        st.warning("请在项目根目录 .env 文件中配置 DEEPSEEK_API_KEY。")
    st.divider()
    st.caption("首次使用知识库时会下载本地 Embedding 模型，需保持网络连接。")

tab_chat, tab_docs, tab_history, tab_about = st.tabs(
    ["智能业务协作", "知识库管理", "运行历史", "项目说明"]
)

with tab_docs:
    st.subheader("企业知识库")
    uploads = st.file_uploader(
        "上传企业资料（PDF / DOCX / TXT / MD）",
        type=["pdf", "docx", "txt", "md"], accept_multiple_files=True
    )
    if st.button("导入知识库", disabled=not uploads):
        progress = st.progress(0)
        for index, file in enumerate(uploads, start=1):
            try:
                count = add_document(file.name, file.getvalue())
                save_document(file.name, count)
                st.success(f"{file.name}：已建立 {count} 个文本片段")
            except Exception as exc:
                st.error(f"{file.name} 导入失败：{type(exc).__name__}: {exc}")
            progress.progress(index / len(uploads))
    st.markdown("#### 已导入记录")
    docs = list_documents()
    if docs:
        st.dataframe([dict(row) for row in docs], use_container_width=True, hide_index=True)
    else:
        st.info("还没有导入资料。可以先上传一份测试制度、产品说明或业务流程文档。")

with tab_chat:
    st.subheader("提交业务问题")
    default_question = "客户反馈：系统无法识别上传合同中的付款条款，请分析原因并给出排查方案。"
    question = st.text_area("业务问题", value=default_question, height=110)
    run = st.button("启动 Multi-Agent 协作", type="primary")
    if run:
        if not settings.api_key:
            st.error("缺少 DeepSeek API Key。先配置 .env，再启动真实模型流程。")
        elif not question.strip():
            st.warning("请先输入业务问题。")
        else:
            system = MultiAgentSystem()
            try:
                with st.spinner("主管、检索、分析、方案和质检 Agent 正在依次协作..."):
                    result = system.run(question)
                save_conversation(question, result["answer"], result["mode"])
                st.session_state["last_result"] = result
            except ModelError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"执行失败：{type(exc).__name__}: {exc}")

    result = st.session_state.get("last_result")
    if result:
        st.markdown("### 最终解决方案")
        st.write(result["answer"])
        st.caption("运行模式：真实模型调用 | 参考资料：" + (", ".join(result["sources"]) or "无"))
        st.markdown("### Agent 执行过程")
        for index, step in enumerate(result["steps"], start=1):
            with st.expander(f"{index}. {step['name']}｜{step['role']}", expanded=(index == 1)):
                st.write(step["output"])
        if st.button("对本次回答进行质量评测"):
            try:
                with st.spinner("评测 Agent 正在检查回答..."):
                    report = evaluate_answer(result["question"], result["answer"], ", ".join(result["sources"]))
                st.markdown("### 质量评测报告")
                st.write(report)
            except ModelError as exc:
                st.error(str(exc))

with tab_history:
    st.subheader("历史对话")
    history = list_conversations()
    if history:
        for row in history:
            with st.expander(f"#{row['id']} · {row['created_at']} · {row['question'][:60]}"):
                st.markdown("**问题**")
                st.write(row["question"])
                st.markdown("**回答**")
                st.write(row["answer"])
        st.caption(f"共显示最近 {len(history)} 条记录")
    else:
        st.info("暂无历史记录。")

with tab_about:
    st.subheader("系统工作流程")
    st.markdown("""
    1. **主管 Agent**：拆解用户任务并安排执行顺序。
    2. **知识检索 Agent**：从上传的企业文档中检索证据。
    3. **业务分析 Agent**：分析需求、可能原因和信息缺口。
    4. **方案设计 Agent**：生成实施步骤、风险和验收标准。
    5. **质量审核 Agent**：检查依据、完整性和潜在幻觉。
    6. **主管 Agent**：汇总各角色结果并交付。
    
    系统采用顺序编排，前一个 Agent 的输出会传递给后续 Agent。
    """)
    st.warning("当前是作品集原型。正式企业部署还需要用户权限、数据脱敏、访问审计、限流、密钥管理和人工审批。")
