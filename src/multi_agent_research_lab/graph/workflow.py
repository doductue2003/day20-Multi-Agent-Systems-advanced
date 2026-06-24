"""LangGraph workflow skeleton."""

from multi_agent_research_lab.agents import (
    AnalystAgent,
    ResearcherAgent,
    SupervisorAgent,
    WriterAgent,
)
from multi_agent_research_lab.core.errors import AgentExecutionError
from multi_agent_research_lab.core.state import ResearchState


class MultiAgentWorkflow:
    """Builds and runs the multi-agent graph.

    Keep orchestration here; keep agent internals in `agents/`.
    """

    def build(self) -> object:
        """Return the local graph node registry.

        This starter keeps orchestration dependency-free. The returned mapping mirrors
        the graph nodes and can be replaced by a LangGraph builder later.
        """

        return {
            "supervisor": SupervisorAgent(),
            "researcher": ResearcherAgent(),
            "analyst": AnalystAgent(),
            "writer": WriterAgent(),
        }

    def run(self, state: ResearchState) -> ResearchState:
        """Execute the graph and return final state."""

        nodes = self.build()
        while True:
            state = nodes["supervisor"].run(state)
            route = state.route_history[-1]
            if route == "done":
                state.add_trace_event("workflow.done", {"iterations": state.iteration})
                return state
            agent = nodes.get(route)
            if agent is None:
                raise AgentExecutionError(f"Unknown route from supervisor: {route}")
            try:
                state = agent.run(state)
            except Exception as exc:
                state.errors.append(f"{route} failed: {exc}")
                state.add_trace_event("workflow.error", {"route": route, "error": str(exc)})
                raise AgentExecutionError(f"{route} failed") from exc
