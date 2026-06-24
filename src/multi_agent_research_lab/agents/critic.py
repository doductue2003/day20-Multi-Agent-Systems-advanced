"""Optional critic agent skeleton for bonus work."""

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState


class CriticAgent(BaseAgent):
    """Optional fact-checking and safety-review agent."""

    name = "critic"

    def run(self, state: ResearchState) -> ResearchState:
        """Validate final answer and append findings."""

        findings = []
        if not state.final_answer:
            findings.append("Final answer is missing.")
        if state.sources and state.final_answer:
            missing = [
                str(index)
                for index in range(1, len(state.sources) + 1)
                if f"[{index}]" not in state.final_answer
            ]
            if missing:
                findings.append(f"Missing citation markers for source(s): {', '.join(missing)}.")
        if not findings:
            findings.append("Final answer includes the expected evidence and citation structure.")

        content = "\n".join(findings)
        state.agent_results.append(
            AgentResult(
                agent=AgentName.CRITIC,
                content=content,
                metadata={"finding_count": len(findings)},
            )
        )
        state.add_trace_event("agent.critic", {"findings": findings})
        return state
