"""Analyst agent skeleton."""

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState


class AnalystAgent(BaseAgent):
    """Turns research notes into structured insights."""

    name = "analyst"

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.analysis_notes`."""

        source_count = len(state.sources)
        evidence_note = (
            f"Evidence base has {source_count} source(s)."
            if source_count
            else "No sources were collected; answer should be marked low confidence."
        )
        state.analysis_notes = "\n".join(
            [
                evidence_note,
                "Key claim 1: Separate research, analysis, and writing improves handoff clarity.",
                (
                    "Key claim 2: Supervisor routing needs explicit stop conditions and "
                    "iteration limits."
                ),
                (
                    "Key claim 3: Benchmarking should compare quality, latency, cost, "
                    "citation coverage, and failures."
                ),
                (
                    "Risk: Offline/mock sources are enough for the lab flow but should "
                    "be replaced for current facts."
                ),
            ]
        )
        state.agent_results.append(
            AgentResult(
                agent=AgentName.ANALYST,
                content=state.analysis_notes,
                metadata={"source_count": source_count},
            )
        )
        state.add_trace_event("agent.analyst", {"source_count": source_count})
        return state
