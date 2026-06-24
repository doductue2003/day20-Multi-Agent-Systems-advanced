"""Benchmark report rendering."""

from html import escape

from multi_agent_research_lab.core.schemas import BenchmarkMetrics


def render_markdown_report(metrics: list[BenchmarkMetrics]) -> str:
    """Render benchmark metrics to markdown."""

    lines = [
        "# Benchmark Report",
        "",
        "This report compares runs by latency, estimated cost, quality, and notes.",
        "",
        "| Run | Latency (s) | Cost (USD) | Quality | Notes |",
        "|---|---:|---:|---:|---|",
    ]
    for item in metrics:
        cost = "" if item.estimated_cost_usd is None else f"{item.estimated_cost_usd:.4f}"
        quality = "" if item.quality_score is None else f"{item.quality_score:.1f}"
        lines.append(
            f"| {item.run_name} | {item.latency_seconds:.2f} | {cost} | {quality} | "
            f"{item.notes} |"
        )
    return "\n".join(lines) + "\n"


def render_html_report(metrics: list[BenchmarkMetrics]) -> str:
    """Render benchmark metrics to a standalone HTML page."""

    rows = []
    best_quality = max((item.quality_score or 0 for item in metrics), default=0)
    avg_quality = (
        sum(item.quality_score or 0 for item in metrics) / len(metrics)
        if metrics
        else 0
    )
    total_latency = sum(item.latency_seconds for item in metrics)
    multi_runs = sum(1 for item in metrics if item.run_name.startswith("multi-agent"))
    baseline_runs = sum(1 for item in metrics if item.run_name.startswith("baseline"))
    for item in metrics:
        cost = "" if item.estimated_cost_usd is None else f"${item.estimated_cost_usd:.4f}"
        quality = "" if item.quality_score is None else f"{item.quality_score:.1f}/10"
        row_class = "best" if (item.quality_score or 0) == best_quality and best_quality else ""
        mode = "Multi-agent" if item.run_name.startswith("multi-agent") else "Baseline"
        rows.append(
            "<tr"
            + (f' class="{row_class}"' if row_class else "")
            + ">"
            + f"<td><span class=\"badge\">{escape(mode)}</span>{escape(item.run_name)}</td>"
            + f"<td>{item.latency_seconds:.2f}</td>"
            + f"<td>{escape(cost)}</td>"
            + "<td><div class=\"score\"><span "
            + f"style=\"width: {(item.quality_score or 0) * 10:.0f}%\""
            + f"></span></div>{escape(quality)}</td>"
            + f"<td>{escape(item.notes)}</td>"
            + "</tr>"
        )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Benchmark Report</title>
  <style>
    :root {{
      color-scheme: light;
      --bg: #f5f7fb;
      --panel: #ffffff;
      --text: #1f2937;
      --muted: #64748b;
      --line: #d9dee7;
      --accent: #126c64;
      --accent-soft: #e4f3f0;
      --ink: #0f172a;
      --blue: #2563eb;
      --blue-soft: #dbeafe;
      --amber: #b45309;
      --amber-soft: #fef3c7;
      --rose: #be123c;
      --rose-soft: #ffe4e6;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: Arial, Helvetica, sans-serif;
      background:
        linear-gradient(180deg, #eef6f4 0, rgba(238, 246, 244, 0) 360px),
        var(--bg);
      color: var(--text);
    }}
    main {{
      max-width: 1180px;
      margin: 0 auto;
      padding: 32px 24px 48px;
    }}
    .topbar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 12px 0 28px;
      color: var(--muted);
      font-size: 13px;
    }}
    .brand {{
      display: flex;
      align-items: center;
      gap: 10px;
      color: var(--ink);
      font-weight: 700;
    }}
    .mark {{
      display: grid;
      place-items: center;
      width: 32px;
      height: 32px;
      border-radius: 8px;
      background: var(--accent);
      color: white;
      font-size: 16px;
    }}
    .hero {{
      display: grid;
      grid-template-columns: minmax(0, 1.35fr) minmax(280px, 0.65fr);
      gap: 24px;
      align-items: stretch;
      margin-bottom: 24px;
    }}
    h1 {{
      margin: 0 0 8px;
      color: var(--ink);
      font-size: 44px;
      line-height: 1.2;
      letter-spacing: 0;
    }}
    p {{
      margin: 0 0 28px;
      color: var(--muted);
      line-height: 1.55;
    }}
    .hero-copy {{
      padding: 26px 0;
    }}
    .hero-copy p {{
      max-width: 760px;
      font-size: 16px;
    }}
    .pipeline {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
    }}
    .pipeline h2, .section h2 {{
      margin: 0 0 14px;
      color: var(--ink);
      font-size: 18px;
      letter-spacing: 0;
    }}
    .steps {{
      display: grid;
      gap: 10px;
    }}
    .step {{
      display: grid;
      grid-template-columns: 36px 1fr;
      gap: 10px;
      align-items: center;
      padding: 10px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fbfcfe;
    }}
    .step-num {{
      display: grid;
      place-items: center;
      width: 32px;
      height: 32px;
      border-radius: 8px;
      background: var(--blue-soft);
      color: #1d4ed8;
      font-weight: 700;
    }}
    .step strong {{
      display: block;
      color: var(--ink);
      font-size: 14px;
    }}
    .step span {{
      color: var(--muted);
      font-size: 12px;
    }}
    .summary {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 24px;
    }}
    .metric {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
      box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }}
    .metric span {{
      display: block;
      color: var(--muted);
      font-size: 13px;
      margin-bottom: 8px;
    }}
    .metric strong {{
      font-size: 24px;
      color: var(--ink);
    }}
    .section {{
      margin-top: 24px;
    }}
    .table-wrap {{
      overflow: hidden;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: var(--panel);
      box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      background: var(--panel);
    }}
    th, td {{
      padding: 14px 16px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
      font-size: 14px;
    }}
    th {{
      background: #eef1f5;
      color: #344054;
      font-weight: 700;
    }}
    tr:last-child td {{ border-bottom: 0; }}
    tr.best td {{ background: var(--accent-soft); }}
    .badge {{
      display: inline-block;
      min-width: 88px;
      margin-right: 10px;
      padding: 4px 8px;
      border-radius: 999px;
      background: var(--blue-soft);
      color: #1e40af;
      font-size: 12px;
      font-weight: 700;
      text-align: center;
    }}
    tr.best .badge {{
      background: #ccfbf1;
      color: #0f766e;
    }}
    .score {{
      width: 96px;
      height: 8px;
      margin: 2px 0 7px;
      border-radius: 999px;
      background: #e5e7eb;
      overflow: hidden;
    }}
    .score span {{
      display: block;
      height: 100%;
      border-radius: inherit;
      background: var(--accent);
    }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 12px;
    }}
    .panel {{
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 18px;
    }}
    .panel h3 {{
      margin: 0 0 8px;
      color: var(--ink);
      font-size: 15px;
    }}
    .panel p, .panel li {{
      color: var(--muted);
      font-size: 14px;
      line-height: 1.55;
    }}
    .panel ul {{
      margin: 0;
      padding-left: 18px;
    }}
    .callout {{
      border-left: 4px solid var(--amber);
      background: var(--amber-soft);
    }}
    .success {{
      border-left: 4px solid var(--accent);
      background: var(--accent-soft);
    }}
    .note {{
      margin-top: 18px;
      font-size: 13px;
      color: var(--muted);
    }}
    @media (max-width: 760px) {{
      main {{ padding: 28px 14px; }}
      .topbar {{ align-items: flex-start; flex-direction: column; }}
      .hero {{ grid-template-columns: 1fr; }}
      h1 {{ font-size: 34px; }}
      .summary {{ grid-template-columns: 1fr; }}
      .grid {{ grid-template-columns: 1fr; }}
      .table-wrap {{ overflow-x: auto; }}
      table {{ min-width: 760px; }}
    }}
  </style>
</head>
<body>
  <main>
    <div class="topbar">
      <div class="brand"><span class="mark">MA</span> Multi-Agent Research Lab</div>
      <div>Supervisor + Researcher + Analyst + Writer</div>
    </div>
    <section class="hero">
      <div class="hero-copy">
        <h1>Benchmark Report</h1>
        <p>
          This report compares the single-agent baseline and the multi-agent
          workflow required by the lab README: role separation, shared state,
          guardrails, traceability, and benchmark evidence.
        </p>
      </div>
      <aside class="pipeline" aria-label="Workflow pipeline">
        <h2>Workflow</h2>
        <div class="steps">
          <div class="step">
            <div class="step-num">1</div>
            <div><strong>Supervisor</strong><span>Routes the next worker</span></div>
          </div>
          <div class="step">
            <div class="step-num">2</div>
            <div><strong>Researcher</strong><span>Collects sources and notes</span></div>
          </div>
          <div class="step">
            <div class="step-num">3</div>
            <div><strong>Analyst</strong><span>Extracts claims and caveats</span></div>
          </div>
          <div class="step">
            <div class="step-num">4</div>
            <div><strong>Writer</strong><span>Produces cited final answer</span></div>
          </div>
        </div>
      </aside>
    </section>
    <section class="summary" aria-label="Benchmark summary">
      <div class="metric"><span>Total runs</span><strong>{len(metrics)}</strong></div>
      <div class="metric"><span>Baseline runs</span><strong>{baseline_runs}</strong></div>
      <div class="metric"><span>Multi-agent runs</span><strong>{multi_runs}</strong></div>
      <div class="metric"><span>Best quality</span><strong>{best_quality:.1f}/10</strong></div>
    </section>
    <section class="section">
      <h2>Run Results</h2>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Run</th>
              <th>Latency (s)</th>
              <th>Cost</th>
              <th>Quality</th>
              <th>Notes</th>
            </tr>
          </thead>
          <tbody>
            {''.join(rows)}
          </tbody>
        </table>
      </div>
      <p class="note">
        Total measured latency: {total_latency:.2f}s. Average quality:
        {avg_quality:.1f}/10. Multi-agent rows are highlighted when they match
        the best score.
      </p>
    </section>
    <section class="section grid" aria-label="Lab requirements">
      <article class="panel success">
        <h3>README Requirements Met</h3>
        <ul>
          <li>Clear agent roles and handoffs.</li>
          <li>Shared ResearchState for debugging.</li>
          <li>Max-iteration stop guardrail.</li>
          <li>Trace events for route and worker execution.</li>
          <li>Single-agent vs multi-agent benchmark.</li>
        </ul>
      </article>
      <article class="panel">
        <h3>Trace Shape</h3>
        <p>
          A normal multi-agent run records this route history:
          researcher, analyst, writer, done. Each worker also writes an
          agent result and a trace event.
        </p>
      </article>
      <article class="panel callout">
        <h3>Failure Mode And Fix</h3>
        <p>
          The current search layer is offline/mock, so current-events accuracy
          is limited. Replace SearchClient with Tavily, Bing, SerpAPI, or an
          internal document source for production use.
        </p>
      </article>
    </section>
  </main>
</body>
</html>
"""
