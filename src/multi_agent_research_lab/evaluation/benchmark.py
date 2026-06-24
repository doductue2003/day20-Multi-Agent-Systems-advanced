"""Benchmark skeleton for single-agent vs multi-agent."""

from time import perf_counter
from typing import Callable

from multi_agent_research_lab.core.schemas import BenchmarkMetrics
from multi_agent_research_lab.core.state import ResearchState


Runner = Callable[[str], ResearchState]


def run_benchmark(
    run_name: str,
    query: str,
    runner: Runner,
) -> tuple[ResearchState, BenchmarkMetrics]:
    """Measure latency and derive lightweight benchmark metrics."""

    started = perf_counter()
    state = runner(query)
    latency = perf_counter() - started
    citation_count = len(state.sources)
    has_answer = bool(state.final_answer)
    has_trace = bool(state.trace)
    quality = 0.0
    quality += 4.0 if has_answer else 0.0
    quality += 2.0 if state.research_notes else 0.0
    quality += 2.0 if state.analysis_notes else 0.0
    quality += 1.0 if citation_count else 0.0
    quality += 1.0 if has_trace else 0.0
    metrics = BenchmarkMetrics(
        run_name=run_name,
        latency_seconds=latency,
        quality_score=quality,
        notes=f"sources={citation_count}; errors={len(state.errors)}",
    )
    return state, metrics
