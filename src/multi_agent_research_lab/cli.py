"""Command-line entrypoint for the lab starter."""

from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel

from multi_agent_research_lab.core.config import get_settings
from multi_agent_research_lab.core.schemas import ResearchQuery
from multi_agent_research_lab.core.state import ResearchState
from multi_agent_research_lab.evaluation.benchmark import run_benchmark
from multi_agent_research_lab.evaluation.report import render_html_report, render_markdown_report
from multi_agent_research_lab.graph.workflow import MultiAgentWorkflow
from multi_agent_research_lab.observability.logging import configure_logging
from multi_agent_research_lab.services.llm_client import LLMClient

app = typer.Typer(help="Multi-Agent Research Lab starter CLI")
console = Console()
DEFAULT_BENCHMARK_QUERIES = [
    "Research GraphRAG state-of-the-art and write a 500-word summary",
    "Compare single-agent and multi-agent workflows for customer support",
    "Summarize production guardrails for LLM agents",
]


def _init() -> None:
    settings = get_settings()
    configure_logging(settings.log_level)


@app.command()
def baseline(
    query: Annotated[str, typer.Option("--query", "-q", help="Research query")],
) -> None:
    """Run a minimal single-agent baseline placeholder."""

    _init()
    request = ResearchQuery(query=query)
    state = ResearchState(request=request)
    response = LLMClient().complete(
        "You are a concise single-agent research assistant.",
        f"Answer this research query for technical learners:\n{query}",
    )
    state.final_answer = response.content
    console.print(Panel.fit(state.final_answer, title="Single-Agent Baseline"))


@app.command("multi-agent")
def multi_agent(
    query: Annotated[str, typer.Option("--query", "-q", help="Research query")],
) -> None:
    """Run the multi-agent workflow skeleton."""

    _init()
    state = ResearchState(request=ResearchQuery(query=query))
    workflow = MultiAgentWorkflow()
    result = workflow.run(state)
    console.print(result.model_dump_json(indent=2))


@app.command()
def benchmark(
    output: Annotated[
        Path,
        typer.Option("--output", "-o", help="Markdown report path"),
    ] = Path("reports/benchmark_report.md"),
    html_output: Annotated[
        Path,
        typer.Option("--html-output", help="HTML report path"),
    ] = Path("reports/benchmark_report.html"),
) -> None:
    """Run baseline and multi-agent benchmark queries and write reports."""

    _init()
    metrics = []

    def run_baseline(query: str) -> ResearchState:
        state = ResearchState(request=ResearchQuery(query=query))
        response = LLMClient().complete(
            "You are a concise single-agent research assistant.",
            f"Answer this research query for technical learners:\n{query}",
        )
        state.final_answer = response.content
        state.add_trace_event("baseline.complete", {"used_provider_cost": response.cost_usd})
        return state

    def run_multi(query: str) -> ResearchState:
        return MultiAgentWorkflow().run(ResearchState(request=ResearchQuery(query=query)))

    for query in DEFAULT_BENCHMARK_QUERIES:
        _, baseline_metrics = run_benchmark(f"baseline: {query[:36]}", query, run_baseline)
        _, multi_metrics = run_benchmark(f"multi-agent: {query[:32]}", query, run_multi)
        metrics.extend([baseline_metrics, multi_metrics])

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_markdown_report(metrics), encoding="utf-8")
    html_output.parent.mkdir(parents=True, exist_ok=True)
    html_output.write_text(render_html_report(metrics), encoding="utf-8")
    console.print(Panel.fit(f"Wrote {output}\nWrote {html_output}", title="Benchmark"))


if __name__ == "__main__":
    app()
