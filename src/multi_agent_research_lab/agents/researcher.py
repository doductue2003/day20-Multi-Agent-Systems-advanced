"""Researcher agent skeleton."""

from multi_agent_research_lab.agents.base import BaseAgent
from multi_agent_research_lab.core.schemas import AgentName, AgentResult
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.services.search_client import SearchClient


class ResearcherAgent(BaseAgent):
    """Collects sources and creates concise research notes."""

    name = "researcher"

    def run(self, state: ResearchState) -> ResearchState:
        """Populate `state.sources` and `state.research_notes`."""

        sources = SearchClient().search(state.request.query, state.request.max_sources)
        state.sources = sources
        notes = []
        for index, source in enumerate(sources, start=1):
            notes.append(f"[{index}] {source.title}: {source.snippet}")
        state.research_notes = "\n".join(notes)
        state.agent_results.append(
            AgentResult(
                agent=AgentName.RESEARCHER,
                content=state.research_notes,
                metadata={"source_count": len(sources)},
            )
        )
        state.add_trace_event(
            "agent.researcher",
            {"source_count": len(sources), "titles": [source.title for source in sources]},
        )
        return state
