# Design Template

## Problem

Build a research assistant that receives a long-form query, gathers relevant sources,
analyzes the evidence, and writes a final answer for technical learners. The system must
also expose trace events and benchmark output so the result can be compared against a
single-agent baseline.

## Why multi-agent?

A single agent can answer quickly, but the intermediate reasoning is hard to inspect and
quality issues are difficult to attribute. A multi-agent workflow separates evidence
collection, analysis, and writing, making the system easier to debug, evaluate, and
improve.

## Agent roles

| Agent | Responsibility | Input | Output | Failure mode |
|---|---|---|---|---|
| Supervisor | Choose the next worker and stop when complete | Shared state | Route: researcher, analyst, writer, or done | Infinite loop if max iterations is missing |
| Researcher | Collect sources and concise notes | Query and max_sources | SourceDocument list and research_notes | Weak or stale sources |
| Analyst | Convert evidence into claims, caveats, and trade-offs | research_notes and sources | analysis_notes | Overstates weak evidence |
| Writer | Produce the final answer with source references | query, analysis_notes, sources | final_answer | Hallucinated claims or missing citations |

## Shared state

- `request`: original query, audience, and source limit.
- `iteration`: guardrail for loop control.
- `route_history`: route trace for debugging.
- `sources`: evidence collected by Researcher.
- `research_notes`: compact source-grounded notes.
- `analysis_notes`: claims, caveats, and benchmark-relevant analysis.
- `final_answer`: user-facing response.
- `agent_results`: structured record of each agent output.
- `trace`: event log for routing and agent execution.
- `errors`: recoverable workflow issues.

## Routing policy

```text
Supervisor
  -> researcher if research_notes is missing
  -> analyst if analysis_notes is missing
  -> writer if final_answer is missing
  -> done if final_answer exists or max_iterations is reached
```

## Guardrails

- Max iterations: `MAX_ITERATIONS`, default 6.
- Timeout: `TIMEOUT_SECONDS`, default 60, reserved for provider calls.
- Retry: provider-specific retry belongs in service clients.
- Fallback: LLM client falls back to deterministic local text; search client uses offline corpus.
- Validation: Pydantic schemas validate query, sources, results, and benchmark metrics.

## Benchmark plan

Queries:

- Research GraphRAG state-of-the-art and write a 500-word summary.
- Compare single-agent and multi-agent workflows for customer support.
- Summarize production guardrails for LLM agents.

Metrics:

- Latency: wall-clock seconds.
- Cost: provider usage when available.
- Quality: lightweight 0-10 score based on answer, research, analysis, citations, and trace.
- Citation coverage: represented by source/citation counts in notes.
- Failure rate: count errors in final state.

Expected outcome: the multi-agent run should have stronger traceability and citation
coverage than the baseline, while the baseline should usually be faster.
