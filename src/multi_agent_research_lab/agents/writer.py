"""Writer agent skeleton."""

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState


class WriterAgent(BaseAgent):
    """Produces final answer from research and analysis notes."""

    name = "writer"

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.final_answer`."""

        citations = []
        for index, source in enumerate(state.sources, start=1):
            ref = source.url or source.title
            citations.append(f"[{index}] {ref}")
        citation_text = "\n".join(citations) if citations else "No external sources available."
        state.final_answer = (
            f"Answer for: {state.request.query}\n\n"
            "Summary:\n"
            "A production-minded multi-agent research system should keep responsibilities "
            "narrow: the Supervisor routes work, the Researcher gathers evidence, the "
            "Analyst turns evidence into claims and caveats, and the Writer produces the "
            "final response. This makes the workflow easier to debug than a single agent "
            "doing every step invisibly.\n\n"
            "Analysis:\n"
            f"{state.analysis_notes or 'No analysis notes were produced.'}\n\n"
            "Sources:\n"
            f"{citation_text}"
        )
        state.agent_results.append(
            AgentResult(
                agent=AgentName.WRITER,
                content=state.final_answer,
                metadata={"citation_count": len(citations)},
            )
        )
        state.add_trace_event("agent.writer", {"citation_count": len(citations)})
        return state
