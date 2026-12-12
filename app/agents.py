from dataclasses import dataclass, asdict
from typing import List, Dict
from app.llm import DeepSeekClient
from app.knowledge_base import search_knowledge

@dataclass
class AgentResult:
    name: str
    role: str
    output: str
    status: str = "完成"

    def to_dict(self):
        return asdict(self)

class MultiAgentSystem:
    """Sequential multi-agent orchestration with explicit context hand-off."""
    def __init__(self, client=None):
        self.client = client or DeepSeekClient()

    def _run_agent(self, name, role, instruction, context):
        output = self.client.chat(
            system_prompt=instruction,
            user_prompt=context,
            temperature=0.2
        )
        return AgentResult(name, role, output)

    def run(self, question: str) -> Dict:
        if not question or not question.strip():
            raise ValueError("请输入业务问题。")
        question = question.strip()
        steps: List[AgentResult] = []

        plan = self._run_agent(
            "主管 Agent", "任务规划与调度",
            "你是企业AI解决方案项目的主管。将问题拆成检索、分析、方案和审核任务。"
            "明确每个角色要完成的工作，避免直接臆测。",
            f"用户问题：{question}\n请给出任务拆分和执行顺序。"
        )
        steps.append(plan)

        evidence = search_knowledge(question, top_k=5)
        evidence_text = "\n\n".join(
            f"[来源：{item['source']} | 相似距离：{item['distance']:.3f}]\n{item['text']}"
            for item in evidence
        ) or "知识库未检索到相关内容。"

        retrieval = self._run_agent(
            "知识检索 Agent", "检索证据与引用来源",
            "你负责整理检索证据。只总结提供的资料，不得编造。资料不足时明确说明。",
            f"问题：{question}\n检索资料：\n{evidence_text}\n"
            "请列出相关事实、来源文件和资料缺口。"
        )
        steps.append(retrieval)

        analyst = self._run_agent(
            "业务分析 Agent", "需求理解与问题分析",
            "你是企业业务分析顾问。区分事实、合理推测和待确认信息，提出问题根因假设。",
            f"问题：{question}\n主管计划：\n{plan.output}\n检索结果：\n{retrieval.output}"
        )
        steps.append(analyst)

        solution = self._run_agent(
            "方案设计 Agent", "生成可执行解决方案",
            "你是企业AI解决方案顾问。给出分步骤、可执行的方案，列出前置条件、风险和验收标准。"
            "不得将未经验证的假设写成事实。",
            f"问题：{question}\n检索结果：\n{retrieval.output}\n分析：\n{analyst.output}"
        )
        steps.append(solution)

        review = self._run_agent(
            "质量审核 Agent", "事实依据、完整性与风险检查",
            "你是严格的质量审核员。检查方案是否有无依据结论、遗漏、风险或不清晰的验收标准。"
            "输出问题清单和审核结论。",
            f"问题：{question}\n检索证据：\n{retrieval.output}\n方案：\n{solution.output}"
        )
        steps.append(review)

        final = self._run_agent(
            "主管 Agent（最终汇总）", "汇总与交付",
            "你是项目主管。综合所有角色输出，形成简洁、可执行的最终答复。"
            "清楚标记证据不足和需要人工确认的事项。",
            f"用户问题：{question}\n计划：{plan.output}\n检索：{retrieval.output}\n"
            f"分析：{analyst.output}\n方案：{solution.output}\n审核：{review.output}\n"
            "请交付最终答复。"
        )
        steps.append(final)

        return {
            "question": question,
            "answer": final.output,
            "steps": [step.to_dict() for step in steps],
            "sources": sorted({item["source"] for item in evidence}),
            "mode": "LIVE",
        }
