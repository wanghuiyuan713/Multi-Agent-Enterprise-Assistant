from app.llm import DeepSeekClient

def evaluate_answer(question: str, answer: str, sources: str) -> str:
    client = DeepSeekClient()
    return client.chat(
        "你是大模型回答质量评测员。请从相关性、完整性、证据支持度、可执行性、幻觉风险"
        "五个维度进行1-5分评价，并给出理由和改进建议。不要把主观判断伪装成客观事实。",
        f"问题：{question}\n参考资料：{sources}\n待评答案：{answer}\n"
        "请用表格输出五项分数、总体判断和改进建议。"
    )
