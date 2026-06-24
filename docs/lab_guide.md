# Lab Guide: Multi-Agent Research System

## Scenario

Build a research assistant that can receive a long-form question, collect sources,
analyze the evidence, and write a final answer. The lab compares two approaches:

1. **Single-agent baseline**: one agent handles the whole task.
2. **Multi-agent workflow**: Supervisor coordinates Researcher, Analyst, and Writer.

## Important Rules

- Do not add agents without a clear reason.
- Each agent must have a distinct responsibility.
- Shared state must be explicit enough for debugging.
- Each step should leave trace/log evidence.
- Benchmark the system instead of judging only by a nice-looking output.

## Milestone 1: Baseline

Suggested files:

- `src/multi_agent_research_lab/cli.py`
- `src/multi_agent_research_lab/services/llm_client.py`

Implemented behavior:

- `baseline` calls `LLMClient.complete`.
- `LLMClient` uses OpenAI when `OPENAI_API_KEY` is configured.
- Without a key, it returns a deterministic local fallback so the lab can run offline.

## Milestone 2: Supervisor

Suggested files:

- `src/multi_agent_research_lab/agents/supervisor.py`
- `src/multi_agent_research_lab/graph/workflow.py`

Routing policy:

- Call Researcher when `research_notes` is missing.
- Call Analyst when `analysis_notes` is missing.
- Call Writer when `final_answer` is missing.
- Stop when `final_answer` exists or `MAX_ITERATIONS` is reached.

## Milestone 3: Worker Agents

Suggested files:

- `agents/researcher.py`
- `agents/analyst.py`
- `agents/writer.py`

Implemented behavior:

- Researcher uses `SearchClient` and stores `sources` plus `research_notes`.
- Analyst creates structured claims, caveats, and evidence notes.
- Writer synthesizes the final answer with source references.
- Optional Critic checks final-answer citation coverage.

## Milestone 4: Trace And Benchmark

Suggested files:

- `observability/tracing.py`
- `evaluation/benchmark.py`
- `evaluation/report.py`

Benchmark metrics:

| Metric | Measurement |
|---|---|
| Latency | Wall-clock time |
| Cost | Provider usage when available |
| Quality | Lightweight 0-10 score |
| Citation coverage | Source/citation count in final state |
| Failure rate | Error count in final state |

Run:

```bash
python -m multi_agent_research_lab.cli benchmark
```

The report is written to `reports/benchmark_report.md`.

## Exit Ticket

Answer these questions:

1. When should you use a multi-agent workflow, and why?
2. When should you avoid a multi-agent workflow, and why?
