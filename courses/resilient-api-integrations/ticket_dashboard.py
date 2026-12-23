"""Inspect the course's SQLite ticket simulator in Streamlit.

Run from the repository root in two terminals:

    mkdir -p .crash-course-artifacts/integrations
    .venv/bin/python courses/resilient-api-integrations/simulator.py \
        --port 18807 --db .crash-course-artifacts/integrations/ticket-dashboard.sqlite3

    uv run --no-project --with 'streamlit>=1.51,<2' --with 'httpx>=0.28,<1' \
        streamlit run courses/resilient-api-integrations/ticket_dashboard.py \
        --server.address 127.0.0.1 --theme.base dark -- --api-port 18807

For inspection alone, pass --db with any SQLite file created by the simulator
and omit --api-port. For API controls, use the same file in both processes.
"""

import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
from urllib.parse import quote

import httpx
import streamlit as st

DEFAULT_DB = (
    Path(__file__).resolve().parents[2]
    / ".crash-course-artifacts/integrations/ticket-dashboard.sqlite3"
)
STYLES = """
<style>
/* Hallmark v2 · Console graphite · shape: app screen · signature: request history beside SQLite records */
/* Critique: put the record and its source at the top, with the API forms beside it. */
:root {
    --surface: oklch(21% 0.009 250);
    --rule: oklch(42% 0.012 250);
    --ink: oklch(95% 0.005 250);
    --muted: oklch(83% 0.008 250);
    --accent: oklch(82% 0.15 80);
    --accent-ink: oklch(18% 0.04 75);
    --field-edge: oklch(66% 0.012 250);
    --body: system-ui, sans-serif;
    --data: ui-monospace, monospace;
}
html, body { overflow-x: clip; }
[data-testid="stMainBlockContainer"] { max-width: 76rem; padding-top: 3rem; }
.ticket-heading {
    background: var(--surface);
    border-block-start: 2px solid var(--accent);
    border-block-end: 1px solid var(--rule);
    color: var(--ink);
    font-family: var(--body);
    padding: 1.25rem 1.5rem;
}
.ticket-heading h1 { color: inherit; margin: 0; padding: 0; font-size: 2rem; min-width: 0; overflow-wrap: break-word; }
.ticket-heading p { color: var(--muted); margin: 0.35rem 0 0; }
[data-testid="stMetricValue"] { font-family: var(--data); font-variant-numeric: tabular-nums; }
[data-testid="stBaseButton-header"] { display: none; }
[data-testid="stBaseButton-primaryFormSubmit"] {
    color: var(--accent-ink);
    background: var(--accent);
    border-color: var(--accent);
}
[data-testid="stBaseButton-primaryFormSubmit"] p { color: var(--accent-ink); }
[data-testid="stTextInputField"] {
    border: 1px solid var(--field-edge);
    border-radius: 0.4rem;
}
[data-testid="data-grid-canvas"]:focus {
    outline: 2px solid var(--accent);
    outline-offset: -3px;
}
:where(button, input, textarea, a, [tabindex]):focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
}
</style>
"""


def read_database(path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")
        tickets = [
            {
                "Ticket ID": row["id"],
                "Title": row["title"],
                "Status": row["status"],
                "Source": row["source"],
            }
            for row in db.execute("""
                SELECT id, json_extract(data, '$.title') AS title,
                    json_extract(data, '$.status') AS status,
                    CASE WHEN snapshot_position IS NULL THEN 'Created' ELSE 'Seed' END AS source
                FROM tickets
                ORDER BY snapshot_position IS NOT NULL, snapshot_position, rowid DESC
            """)
        ]
        count = db.execute("SELECT COUNT(*) FROM request_log").fetchone()[0]
        requests = [
            dict(row) for row in db.execute("""
                SELECT id AS "Request #", recorded_at AS "Time (UTC)",
                    method AS "Method", path AS "Path", handler_status AS "Status",
                    fault AS "Fault", created_ticket_id AS "Created ticket"
                FROM request_log ORDER BY id DESC LIMIT 100
            """)
        ]
    return tickets, requests, count


def call_api(port, method, path, *, payload=None):
    token = "course-read-token" if method == "GET" else "course-write-token"
    try:
        with httpx.Client(
            base_url=f"http://127.0.0.1:{port}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=3.0,
            trust_env=False,
        ) as client:
            response = client.request(method, path, json=payload)
    except httpx.RequestError as exc:
        return {
            "error": f"{type(exc).__name__}. Check the simulator and the request log before trying again.",
        }
    try:
        body = response.json()
    except ValueError:
        body = response.text
    return {"status": response.status_code, "body": body}


def api_controls(port):
    st.subheader("Try the API")
    if port is None:
        st.caption("Inspection mode. Start the app with --api-port to enable requests.")
        return

    st.caption(f"Loopback simulator at 127.0.0.1:{port}")
    with st.form("fetch-ticket"):
        ticket_id = st.text_input("Ticket ID", value="1", max_chars=120)
        fetch = st.form_submit_button("Fetch ticket", type="primary")
    with st.form("create-ticket"):
        title = st.text_input("New ticket title", max_chars=120)
        create = st.form_submit_button("Create ticket")

    if fetch:
        ticket_id = ticket_id.strip()
        if not ticket_id or ticket_id in {".", ".."} or "/" in ticket_id:
            st.session_state.api_result = {"error": "Enter one ticket ID, such as 1."}
        else:
            st.session_state.api_result = call_api(
                port, "GET", f"/tickets/{quote(ticket_id, safe='')}",
            )
    if create:
        if not title.strip():
            st.session_state.api_result = {"error": "Enter a title before creating a ticket."}
        else:
            st.session_state.api_result = call_api(
                port, "POST", "/tickets", payload={"title": title.strip()},
            )

    result = st.session_state.get("api_result")
    if result:
        if "error" in result:
            st.error(result["error"])
        else:
            status = result["status"]
            if 200 <= status < 300:
                st.success(f"HTTP {status}")
            else:
                st.error(f"HTTP {status}")
            st.code(json.dumps(result["body"], ensure_ascii=False, indent=2), language="json")


def main():
    parser = argparse.ArgumentParser(description="Inspect the SQLite-backed ticket simulator.")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--api-port", type=int)
    args = parser.parse_args()
    if args.api_port is not None and not 1 <= args.api_port <= 65535:
        parser.error("--api-port must be between 1 and 65535")

    st.set_page_config(page_title="Ticket simulator", layout="wide")
    st.html(STYLES)
    st.html("""
        <section class="ticket-heading">
            <h1>Ticket simulator</h1>
            <p>Inspect SQLite records and trace the requests that created them.</p>
        </section>
    """)
    st.caption(f"SQLite file  {args.db.resolve()}")
    st.button("Refresh data", help="Read SQLite again without sending a request to the simulator.")

    if not args.db.is_file():
        st.warning("SQLite file not found. Start the simulator with --db or pass an existing file.")
        return

    data, controls = st.columns([3, 2], gap="large")
    # Run form submissions first so the tables include any changes on this rerun.
    with controls:
        api_controls(args.api_port)

    with data:
        try:
            with st.spinner("Reading SQLite"):
                tickets, requests, request_count = read_database(args.db)
        except sqlite3.Error as exc:
            st.error(f"Could not read the simulator database. {exc}")
            return

        ticket_count, total_requests = st.columns(2)
        ticket_count.metric("Stored tickets", len(tickets))
        total_requests.metric("Recorded requests", request_count)
        tickets_tab, requests_tab = st.tabs(["Tickets", "Request log"])
        with tickets_tab:
            if tickets:
                st.dataframe(tickets, hide_index=True, width="stretch")
            else:
                st.info("No tickets yet. Create a ticket to add a row.")
        with requests_tab:
            if requests:
                st.dataframe(requests, hide_index=True, width="stretch")
                st.caption(
                    f"Showing {len(requests)} of {request_count} requests. "
                    "Status comes from the backend handler. Check Fault for scripted transport failures."
                )
            else:
                st.info("No requests recorded yet. Fetch or create a ticket to add an entry.")


if __name__ == "__main__":
    main()
