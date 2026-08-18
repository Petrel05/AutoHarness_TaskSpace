from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from html import escape
import json
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from .long30_diagnostics import (
    inspect_long30_run,
    render_long30_batch_review_markdown,
    render_long30_review_index_html,
    render_long30_review_index_markdown,
)


def render_long30_dashboard_html(
    out_dir: str | Path,
    *,
    refresh_seconds: int = 3,
) -> str:
    inspection = inspect_long30_run(out_dir)
    return _with_auto_refresh(inspection.html, max(1, int(refresh_seconds)))


def render_long30_live_monitor_html(
    out_dir: str | Path,
    *,
    refresh_seconds: int = 2,
) -> str:
    payload = load_long30_live_payload(out_dir)
    return _render_live_monitor_html(payload, refresh_seconds=max(1, int(refresh_seconds)))


def load_long30_dashboard_payload(out_dir: str | Path) -> dict[str, Any]:
    return inspect_long30_run(out_dir).payload


def load_long30_live_payload(
    out_dir: str | Path,
    *,
    event_limit: int = 80,
) -> dict[str, Any]:
    run_dir = Path(out_dir)
    diagnostics = load_long30_dashboard_payload(run_dir)
    events = _read_jsonl(run_dir / "stage_events.jsonl")
    event_limit = max(1, int(event_limit))
    return {
        "out_dir": str(run_dir),
        "workflow_name": diagnostics.get("workflow_name"),
        "case_id": diagnostics.get("case_id"),
        "score": diagnostics.get("score"),
        "flags": diagnostics.get("flags") or [],
        "recommendations": diagnostics.get("recommendations") or [],
        "prompt_visibility": diagnostics.get("prompt_visibility") or {},
        "mechanism_audit": diagnostics.get("mechanism_audit") or [],
        "active_llm_calls": diagnostics.get("active_llm_calls") or [],
        "stage_cards": diagnostics.get("stage_cards") or [],
        "batch_chains": diagnostics.get("batch_chains") or [],
        "event_count": len(events),
        "next_event_index": len(events),
        "stage_events": events[-event_limit:],
    }


def load_long30_stage_events_since(
    out_dir: str | Path,
    *,
    after: int = 0,
    limit: int = 200,
) -> dict[str, Any]:
    return _stage_events_since(Path(out_dir), after=after, limit=limit)


def render_long30_stage_events_sse(payload: dict[str, Any]) -> str:
    return _events_sse(payload)


def make_long30_dashboard_server(
    out_dir: str | Path,
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
    refresh_seconds: int = 3,
) -> ThreadingHTTPServer:
    """Create a read-only dashboard server for a long30 run directory."""

    run_dir = Path(out_dir)
    if not run_dir.exists():
        raise FileNotFoundError(run_dir)
    refresh_seconds = max(1, int(refresh_seconds))

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802 - stdlib hook name
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            query = parse_qs(parsed.query)
            if path in {"/", "/index.html"}:
                html = render_long30_dashboard_html(
                    run_dir,
                    refresh_seconds=refresh_seconds,
                )
                self._send_text(html, content_type="text/html; charset=utf-8")
                return
            if path == "/live.html":
                self._send_text(
                    render_long30_live_monitor_html(
                        run_dir,
                        refresh_seconds=refresh_seconds,
                    ),
                    content_type="text/html; charset=utf-8",
                )
                return
            if path == "/review_index.html":
                payload = load_long30_dashboard_payload(run_dir)
                markdown = render_long30_review_index_markdown(payload)
                html = render_long30_review_index_html(payload, markdown)
                self._send_text(
                    _with_auto_refresh(html, refresh_seconds),
                    content_type="text/html; charset=utf-8",
                )
                return
            if path == "/review_index.md":
                self._send_text(
                    render_long30_review_index_markdown(load_long30_dashboard_payload(run_dir)),
                    content_type="text/markdown; charset=utf-8",
                )
                return
            if path == "/diagnostics.json":
                self._send_text(
                    json.dumps(load_long30_dashboard_payload(run_dir), ensure_ascii=False, indent=2) + "\n",
                    content_type="application/json; charset=utf-8",
                )
                return
            if path == "/live.json":
                limit = _query_int(query, "limit", 80)
                self._send_text(
                    json.dumps(
                        load_long30_live_payload(run_dir, event_limit=limit),
                        ensure_ascii=False,
                        indent=2,
                    )
                    + "\n",
                    content_type="application/json; charset=utf-8",
                )
                return
            if path == "/events.json":
                after = _query_int(query, "after", 0)
                limit = _query_int(query, "limit", 200)
                self._send_text(
                    json.dumps(
                        load_long30_stage_events_since(run_dir, after=after, limit=limit),
                        ensure_ascii=False,
                        indent=2,
                    )
                    + "\n",
                    content_type="application/json; charset=utf-8",
                )
                return
            if path == "/events.sse":
                after = _query_int(query, "after", 0)
                limit = _query_int(query, "limit", 200)
                payload = load_long30_stage_events_since(run_dir, after=after, limit=limit)
                self._send_text(
                    render_long30_stage_events_sse(payload),
                    content_type="text/event-stream; charset=utf-8",
                )
                return
            if path == "/stage_events.jsonl":
                self._send_file(run_dir / "stage_events.jsonl", "application/x-ndjson; charset=utf-8")
                return
            if path == "/llm_checkpoint.jsonl":
                self._send_file(run_dir / "llm_checkpoint.jsonl", "application/x-ndjson; charset=utf-8")
                return
            if path.startswith("/stage_outputs/"):
                filename = Path(path.removeprefix("/stage_outputs/")).name
                self._send_file(run_dir / "stage_outputs" / filename, "text/markdown; charset=utf-8")
                return
            if path.startswith("/batch_reviews/"):
                filename = Path(path.removeprefix("/batch_reviews/")).name
                try:
                    text = render_long30_batch_review_markdown(run_dir, filename)
                except FileNotFoundError:
                    self.send_error(404, "Batch review not found")
                    return
                self._send_text(text, content_type="text/markdown; charset=utf-8")
                return
            if path == "/healthz":
                self._send_text("ok\n", content_type="text/plain; charset=utf-8")
                return
            self.send_error(404, "Not found")

        def log_message(self, format: str, *args: Any) -> None:
            return

        def _send_text(self, text: str, *, content_type: str) -> None:
            data = text.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _send_file(self, path: Path, content_type: str) -> None:
            if not path.exists():
                self.send_error(404, "File not found")
                return
            data = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    return ThreadingHTTPServer((host, int(port)), Handler)


def serve_long30_dashboard(
    out_dir: str | Path,
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
    refresh_seconds: int = 3,
) -> None:
    server = make_long30_dashboard_server(
        out_dir,
        host=host,
        port=port,
        refresh_seconds=refresh_seconds,
    )
    actual_host, actual_port = server.server_address
    print(f"Long30 dashboard: http://{actual_host}:{actual_port}/", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def _render_live_monitor_html(payload: dict[str, Any], *, refresh_seconds: int) -> str:
    refresh_ms = max(1, int(refresh_seconds)) * 1000
    initial_payload = json.dumps(payload, ensure_ascii=False)
    flags_html = _live_flags_html(payload.get("flags") or [])
    mechanism_html = _live_mechanism_rows_html(payload.get("mechanism_audit") or [])
    stages_html = _live_stage_cards_html(payload.get("stage_cards") or [])
    batches_html = _live_batch_rows_html(payload.get("batch_chains") or [])
    active_calls_html = _live_active_calls_html(payload.get("active_llm_calls") or [])
    events_html = _live_events_rows_html(payload.get("stage_events") or [])
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>Long30 Live Monitor</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 0; color: #202124; background: #f8fafc; line-height: 1.5; }}
    header {{ background: #ffffff; border-bottom: 1px solid #d8dee4; padding: 20px 28px; position: sticky; top: 0; z-index: 2; }}
    main {{ max-width: 1220px; margin: 0 auto; padding: 22px 28px; }}
    h1, h2, h3 {{ margin: 0 0 10px; }}
    a {{ color: #1d4ed8; text-decoration: none; }}
    code {{ background: #eef2f7; padding: 1px 4px; border-radius: 4px; }}
    .topline {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px 18px; }}
    .nav {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 10px; }}
    .nav a {{ border: 1px solid #d8dee4; border-radius: 8px; padding: 7px 10px; background: #ffffff; color: #1f2937; }}
    .cards {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; margin: 16px 0; }}
    .card, section.panel {{ border: 1px solid #d8dee4; border-radius: 8px; background: #ffffff; padding: 14px; }}
    .card span {{ color: #57606a; display: block; font-size: 13px; }}
    .card strong {{ display: block; font-size: 24px; margin-top: 3px; }}
    .grid2 {{ display: grid; grid-template-columns: minmax(280px, .9fr) minmax(360px, 1.5fr); gap: 14px; }}
    .stage-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 10px; }}
    .stage {{ border: 1px solid #d8dee4; border-radius: 8px; padding: 12px; background: #ffffff; }}
    .stage.fail {{ border-left: 5px solid #dc2626; }}
    .stage.warn {{ border-left: 5px solid #ca8a04; }}
    .stage.active {{ border-left: 5px solid #2563eb; }}
    .stage.ok {{ border-left: 5px solid #16a34a; }}
    .stage.unknown {{ border-left: 5px solid #64748b; }}
    .badge {{ display: inline-block; padding: 2px 7px; border-radius: 999px; font-size: 12px; font-weight: 700; background: #e5e7eb; }}
    .status-fail {{ color: #9f1239; font-weight: 700; }}
    .status-warn {{ color: #a16207; font-weight: 700; }}
    .status-active {{ color: #1d4ed8; font-weight: 700; }}
    .status-ok {{ color: #166534; font-weight: 700; }}
    .flags {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 0; padding: 0; list-style: none; }}
    .flags li {{ background: #fff1f2; color: #9f1239; border-radius: 999px; padding: 3px 8px; font-size: 13px; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
    th, td {{ border-bottom: 1px solid #e5e7eb; padding: 7px; text-align: left; vertical-align: top; }}
    th {{ color: #57606a; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; }}
    .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12px; }}
    @media (max-width: 760px) {{ .grid2 {{ grid-template-columns: 1fr; }} header {{ position: static; }} }}
  </style>
</head>
<body>
  <header>
    <div class="topline">
      <h1>Long30 Live Monitor</h1>
      <span>Workflow <code id="workflow-name">{escape(str(payload.get("workflow_name") or ""))}</code></span>
      <span>Case <code id="case-id">{escape(str(payload.get("case_id") or ""))}</code></span>
      <span>Events <strong id="event-count">{escape(str(payload.get("event_count") or 0))}</strong></span>
      <span>Updated <strong id="live-updated">initial</strong></span>
    </div>
    <div class="nav">
      <a href="/">Dashboard</a>
      <a href="/review_index.html">Review Index</a>
      <a href="/diagnostics.json">Diagnostics JSON</a>
      <a href="/stage_events.jsonl">Stage Events</a>
      <a href="/llm_checkpoint.jsonl">Checkpoints</a>
    </div>
  </header>
  <main>
    <div class="cards">
      <section class="card"><span>Score</span><strong id="score">{escape(str(payload.get("score")))}</strong></section>
      <section class="card"><span>Active Calls</span><strong id="active-count">{escape(str(len(payload.get("active_llm_calls") or [])))}</strong></section>
      <section class="card"><span>Flags</span><strong id="flag-count">{escape(str(len(payload.get("flags") or [])))}</strong></section>
      <section class="card"><span>Next Event</span><strong id="next-event-index">{escape(str(payload.get("next_event_index") or 0))}</strong></section>
    </div>
    <section class="panel">
      <h2>High Signal Flags</h2>
      <ul class="flags" id="flags">{flags_html}</ul>
    </section>
    <section class="panel">
      <h2>Mechanism Audit</h2>
      <table><thead><tr><th>Mechanism</th><th>Status</th><th>Populated</th><th>Passed</th><th>Verified</th></tr></thead><tbody id="mechanism-audit">{mechanism_html}</tbody></table>
    </section>
    <section class="panel">
      <h2>Stage Cards</h2>
      <div class="stage-grid" id="stage-cards">{stages_html}</div>
    </section>
    <div class="grid2">
      <section class="panel">
        <h2>Active LLM Calls</h2>
        <div id="active-calls">{active_calls_html}</div>
      </section>
      <section class="panel">
        <h2>Recent Stage Events</h2>
        <table><thead><tr><th>#</th><th>Event</th><th>Detail</th></tr></thead><tbody id="stage-events">{events_html}</tbody></table>
      </section>
    </div>
    <section class="panel">
      <h2>Batch Chains</h2>
      <table><thead><tr><th>Batch</th><th>Status</th><th>Calls</th><th>Prompt</th><th>Plan</th><th>Warnings</th></tr></thead><tbody id="batch-chains">{batches_html}</tbody></table>
    </section>
  </main>
  <script>
    window.__LONG30_LIVE_INITIAL__ = {initial_payload};
    const refreshMs = {refresh_ms};
    function esc(value) {{
      return String(value ?? "").replace(/[&<>"']/g, ch => ({{"&":"&amp;","<":"&lt;",">":"&gt;","\\\"":"&quot;","'":"&#39;"}}[ch]));
    }}
    function cls(status) {{
      const value = String(status || "unknown");
      return ["ok", "warn", "fail", "active", "unknown"].includes(value) ? value : "unknown";
    }}
    function detail(event) {{
      const keys = ["purpose", "batch", "episode", "phase", "source", "accepted", "reason", "score", "valid_json", "skip_reason", "total_tokens", "completion_chars"];
      return keys.filter(key => event && event[key] !== undefined && event[key] !== null && event[key] !== "").map(key => `${{key}}=${{event[key]}}`).join(", ");
    }}
    function render(data) {{
      document.getElementById("workflow-name").textContent = data.workflow_name || "";
      document.getElementById("case-id").textContent = data.case_id || "";
      document.getElementById("event-count").textContent = data.event_count || 0;
      document.getElementById("next-event-index").textContent = data.next_event_index || 0;
      document.getElementById("score").textContent = data.score ?? "None";
      document.getElementById("active-count").textContent = (data.active_llm_calls || []).length;
      document.getElementById("flag-count").textContent = (data.flags || []).length;
      document.getElementById("flags").innerHTML = (data.flags || []).length ? data.flags.map(flag => `<li>${{esc(flag)}}</li>`).join("") : "<li>No flags</li>";
      document.getElementById("mechanism-audit").innerHTML = (data.mechanism_audit || []).map(item => {{
        const status = cls(item.status);
        return `<tr><td><code>${{esc(item.mechanism || "")}}</code><br>${{esc(item.title || "")}}</td><td><span class="status-${{status}}">${{esc(status)}}</span></td><td><code>${{esc(item.populated || "")}}</code></td><td><code>${{esc(item.passed_forward || "")}}</code></td><td><code>${{esc(item.verified || "")}}</code></td></tr>`;
      }}).join("") || "<tr><td colspan='5'>No mechanism audit.</td></tr>";
      document.getElementById("stage-cards").innerHTML = (data.stage_cards || []).map(card => {{
        const status = cls(card.status);
        const flags = (card.flags || []).map(flag => `<code>${{esc(flag)}}</code>`).join(" ");
        return `<article class="stage ${{status}}"><h3>${{esc(card.title || card.stage)}}</h3><p><span class="badge">${{esc(status)}}</span> ${{esc(card.llm_call_count || 0)}} calls, ${{esc(card.total_tokens || 0)}} tokens</p><p>Prompt ${{esc(card.prompt_saved_count || 0)}}/${{esc(card.llm_call_count || 0)}}</p><p>${{flags}}</p></article>`;
      }}).join("") || "<p>No stage cards.</p>";
      document.getElementById("active-calls").innerHTML = (data.active_llm_calls || []).map(call => `<p><code>${{esc(call.purpose)}}</code><br><span class="mono">${{esc(call.timestamp || "")}}</span></p>`).join("") || "<p>No active calls.</p>";
      document.getElementById("stage-events").innerHTML = (data.stage_events || []).map((event, index) => `<tr><td>${{index + 1}}</td><td><code>${{esc(event.event)}}</code></td><td>${{esc(detail(event))}}</td></tr>`).join("") || "<tr><td colspan='3'>No events.</td></tr>";
      document.getElementById("batch-chains").innerHTML = (data.batch_chains || []).map(chain => {{
        const status = cls(chain.status);
        const prompt = `${{chain.prompt_saved_count || 0}}/${{chain.llm_call_count || 0}}`;
        const warnings = (chain.warnings || []).join(", ");
        return `<tr><td>${{esc(chain.batch)}}</td><td><span class="status-${{status}}">${{esc(status)}}</span></td><td>${{esc(chain.llm_call_count || 0)}}</td><td><code>${{esc(prompt)}}</code></td><td>${{esc(chain.plan_anchor_max ?? "")}}</td><td><code>${{esc(warnings)}}</code></td></tr>`;
      }}).join("") || "<tr><td colspan='6'>No batch chains.</td></tr>";
      document.getElementById("live-updated").textContent = new Date().toLocaleTimeString();
    }}
    async function refreshLive() {{
      try {{
        const response = await fetch(`/live.json?limit=50&t=${{Date.now()}}`, {{cache: "no-store"}});
        if (!response.ok) return;
        render(await response.json());
      }} catch (error) {{}}
    }}
    render(window.__LONG30_LIVE_INITIAL__);
    setInterval(refreshLive, refreshMs);
  </script>
</body>
</html>
"""


def _live_flags_html(flags: list[Any]) -> str:
    if not flags:
        return "<li>No flags</li>"
    return "\n".join(f"<li>{escape(str(flag))}</li>" for flag in flags)


def _live_mechanism_rows_html(audit: list[dict[str, Any]]) -> str:
    if not audit:
        return "<tr><td colspan='5'>No mechanism audit.</td></tr>"
    rows = []
    for item in audit[:40]:
        status = _live_status(item.get("status"))
        rows.append(
            "<tr>"
            f"<td><code>{escape(str(item.get('mechanism') or ''))}</code><br>"
            f"{escape(str(item.get('title') or ''))}</td>"
            f"<td><span class='status-{escape(status)}'>{escape(status)}</span></td>"
            f"<td><code>{escape(str(item.get('populated') or ''))}</code></td>"
            f"<td><code>{escape(str(item.get('passed_forward') or ''))}</code></td>"
            f"<td><code>{escape(str(item.get('verified') or ''))}</code></td>"
            "</tr>"
        )
    return "\n".join(rows)


def _live_stage_cards_html(cards: list[dict[str, Any]]) -> str:
    if not cards:
        return "<p>No stage cards.</p>"
    rows = []
    for card in cards:
        status = _live_status(card.get("status"))
        flags = " ".join(f"<code>{escape(str(flag))}</code>" for flag in (card.get("flags") or []))
        rows.append(
            f"<article class='stage {escape(status)}'>"
            f"<h3>{escape(str(card.get('title') or card.get('stage') or 'Stage'))}</h3>"
            f"<p><span class='badge'>{escape(status)}</span> "
            f"{escape(str(card.get('llm_call_count') or 0))} calls, "
            f"{escape(str(card.get('total_tokens') or 0))} tokens</p>"
            f"<p>Prompt {escape(str(card.get('prompt_saved_count') or 0))}/"
            f"{escape(str(card.get('llm_call_count') or 0))}</p>"
            f"<p>{flags}</p>"
            "</article>"
        )
    return "\n".join(rows)


def _live_batch_rows_html(chains: list[dict[str, Any]]) -> str:
    if not chains:
        return "<tr><td colspan='6'>No batch chains.</td></tr>"
    rows = []
    for chain in chains[:120]:
        status = _live_status(chain.get("status"))
        prompt = f"{chain.get('prompt_saved_count') or 0}/{chain.get('llm_call_count') or 0}"
        warnings = ", ".join(str(item) for item in (chain.get("warnings") or []))
        plan_anchor = chain.get("plan_anchor_max")
        rows.append(
            "<tr>"
            f"<td>{escape(str(chain.get('batch') or ''))}</td>"
            f"<td><span class='status-{escape(status)}'>{escape(status)}</span></td>"
            f"<td>{escape(str(chain.get('llm_call_count') or 0))}</td>"
            f"<td><code>{escape(prompt)}</code></td>"
            f"<td>{escape(str(plan_anchor if plan_anchor is not None else ''))}</td>"
            f"<td><code>{escape(warnings)}</code></td>"
            "</tr>"
        )
    return "\n".join(rows)


def _live_active_calls_html(calls: list[dict[str, Any]]) -> str:
    if not calls:
        return "<p>No active calls.</p>"
    return "\n".join(
        f"<p><code>{escape(str(call.get('purpose') or ''))}</code><br>"
        f"<span class='mono'>{escape(str(call.get('timestamp') or ''))}</span></p>"
        for call in calls
    )


def _live_events_rows_html(events: list[dict[str, Any]]) -> str:
    if not events:
        return "<tr><td colspan='3'>No events.</td></tr>"
    rows = []
    for index, event in enumerate(events, start=1):
        rows.append(
            "<tr>"
            f"<td>{index}</td>"
            f"<td><code>{escape(str(event.get('event') or ''))}</code></td>"
            f"<td>{escape(_live_event_detail(event))}</td>"
            "</tr>"
        )
    return "\n".join(rows)


def _live_event_detail(event: dict[str, Any]) -> str:
    keys = [
        "purpose",
        "batch",
        "episode",
        "phase",
        "source",
        "accepted",
        "reason",
        "score",
        "valid_json",
        "skip_reason",
        "total_tokens",
        "completion_chars",
    ]
    parts = []
    for key in keys:
        value = event.get(key)
        if value not in (None, ""):
            parts.append(f"{key}={value}")
    return ", ".join(parts)


def _live_status(value: Any) -> str:
    status = str(value or "unknown")
    if status in {"ok", "warn", "fail", "active", "unknown"}:
        return status
    return "unknown"


def _with_auto_refresh(html: str, refresh_seconds: int) -> str:
    marker = "</head>"
    refresh = (
        f"  <meta http-equiv=\"refresh\" content=\"{int(refresh_seconds)}\">\n"
        "  <script>window.__LONG30_DASHBOARD_LIVE__ = true;</script>\n"
    )
    if marker in html:
        return html.replace(marker, refresh + marker, 1)
    return refresh + html


def _query_int(query: dict[str, list[str]], name: str, default: int) -> int:
    values = query.get(name) or []
    if not values:
        return default
    try:
        return int(values[0])
    except (TypeError, ValueError):
        return default


def _stage_events_since(run_dir: Path, *, after: int, limit: int) -> dict[str, Any]:
    events = _read_jsonl(run_dir / "stage_events.jsonl")
    start = max(0, int(after))
    limit = max(1, min(1000, int(limit)))
    selected = events[start : start + limit]
    return {
        "out_dir": str(run_dir),
        "after": start,
        "event_count": len(events),
        "next_event_index": start + len(selected),
        "has_more": start + len(selected) < len(events),
        "events": selected,
    }


def _events_sse(payload: dict[str, Any]) -> str:
    events = payload.get("events") if isinstance(payload.get("events"), list) else []
    start = int(payload.get("after") or 0)
    if not events:
        return (
            f"id: {start}\n"
            "event: heartbeat\n"
            f"data: {json.dumps({'event_count': payload.get('event_count', 0)}, ensure_ascii=False)}\n\n"
        )
    chunks = []
    for offset, event in enumerate(events, start=start + 1):
        chunks.append(
            "id: "
            + str(offset)
            + "\n"
            + "event: stage_event\n"
            + "data: "
            + json.dumps(event, ensure_ascii=False)
            + "\n"
        )
    return "\n".join(chunks) + "\n"


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(item, dict):
            rows.append(item)
    return rows
