"""Search client abstraction for ResearcherAgent."""

from multi_agent_research_lab.core.schemas import SourceDocument


class SearchClient:
    """Provider-agnostic search client skeleton."""

    def search(self, query: str, max_results: int = 5) -> list[SourceDocument]:
        """Search for documents relevant to a query.

        The lab default is an offline corpus so tests and demos run without API keys.
        Swap this method with Tavily/Bing/SerpAPI when live search is required.
        """

        normalized = query.lower()
        corpus = [
            SourceDocument(
                title="Building Effective Agents",
                url="https://www.anthropic.com/engineering/building-effective-agents",
                snippet=(
                    "Agentic systems work best when workflows are simple, roles are clear, "
                    "and tools/feedback loops are added only where they improve outcomes."
                ),
                metadata={"provider": "offline", "topic": "agent-design"},
            ),
            SourceDocument(
                title="OpenAI Agents SDK Orchestration",
                url="https://developers.openai.com/api/docs/guides/agents/orchestration",
                snippet=(
                    "Multi-agent orchestration commonly uses routing, handoffs, guardrails, "
                    "and shared context to coordinate specialized agents."
                ),
                metadata={"provider": "offline", "topic": "orchestration"},
            ),
            SourceDocument(
                title="LangGraph Concepts",
                url="https://langchain-ai.github.io/langgraph/concepts/",
                snippet=(
                    "Graph-based agent workflows model nodes, edges, conditional routing, "
                    "state updates, and stop conditions for long-running tasks."
                ),
                metadata={"provider": "offline", "topic": "workflow"},
            ),
            SourceDocument(
                title="LangSmith Tracing",
                url="https://docs.smith.langchain.com/",
                snippet=(
                    "Tracing helps inspect each model/tool call, measure latency, compare "
                    "runs, and debug failures in LLM applications."
                ),
                metadata={"provider": "offline", "topic": "observability"},
            ),
            SourceDocument(
                title="GraphRAG Overview",
                url="https://www.microsoft.com/en-us/research/project/graphrag/",
                snippet=(
                    "GraphRAG combines retrieval-augmented generation with graph structure "
                    "to improve synthesis across connected entities and documents."
                ),
                metadata={"provider": "offline", "topic": "graphrag"},
            ),
        ]
        scored = sorted(
            corpus,
            key=lambda item: sum(
                token in (item.title + " " + item.snippet).lower()
                for token in normalized.split()
            ),
            reverse=True,
        )
        return scored[:max_results]
