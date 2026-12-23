"""Fictional ticket service with deterministic transport and actual loopback HTTP.

Use the default in-memory fixtures or opt into a SQLite file for inspection.
"""

from collections import deque
from contextlib import closing, contextmanager
from copy import deepcopy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
from threading import Lock
import time

import httpx

TOKENS = {"course-read-token": "reader", "course-write-token": "writer"}
DEFAULT_TICKETS = [
    {"id": str(i), "title": f"Fictional ticket {i}", "status": "open"}
    for i in range(1, 6)
]


class TicketService:
    def __init__(
        self, scripts=None, *, idempotency=True, snapshot="snap-1", tickets=None, db_path=None
    ):
        self.initial_scripts = deepcopy(scripts or {})
        self.scripts = {
            name: deque(deepcopy(rows)) for name, rows in self.initial_scripts.items()
        }
        self.idempotency = idempotency
        self.snapshot = snapshot
        self.snapshot_records = deepcopy(
            DEFAULT_TICKETS if tickets is None else tickets
        )
        self.db_path = Path(db_path).resolve() if db_path is not None else None
        self.tickets = (
            {row["id"]: deepcopy(row) for row in self.snapshot_records}
            if self.db_path is None
            else None
        )
        self.keys = {}
        self.calls = 0
        self.side_effects = 0
        self.observed = []
        self.lock = Lock()
        if self.db_path is not None:
            self._initialize_database()

    @contextmanager
    def _transaction(self):
        with closing(sqlite3.connect(self.db_path)) as db, db:
            # The request log and any ticket or key changes commit together.
            db.execute("BEGIN IMMEDIATE")
            yield db

    def _initialize_database(self):
        with self._transaction() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS tickets (
                    id TEXT PRIMARY KEY,
                    data TEXT NOT NULL,
                    snapshot_position INTEGER UNIQUE
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS ticket_snapshot (
                    singleton INTEGER PRIMARY KEY CHECK (singleton = 1),
                    name TEXT NOT NULL
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS idempotency_keys (
                    principal TEXT NOT NULL,
                    method TEXT NOT NULL,
                    path TEXT NOT NULL,
                    key TEXT NOT NULL,
                    digest TEXT NOT NULL,
                    response TEXT NOT NULL,
                    PRIMARY KEY (principal, method, path, key)
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS request_log (
                    id INTEGER PRIMARY KEY,
                    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    method TEXT NOT NULL,
                    path TEXT NOT NULL,
                    handler_status INTEGER NOT NULL,
                    fault TEXT,
                    created_ticket_id TEXT
                )
            """)
            seeded = db.execute(
                "INSERT OR IGNORE INTO ticket_snapshot (singleton, name) VALUES (1, ?)",
                (self.snapshot,),
            ).rowcount
            if seeded:
                db.executemany(
                    "INSERT INTO tickets (id, data, snapshot_position) VALUES (?, ?, ?)",
                    (
                        (row["id"], json.dumps(row), position)
                        for position, row in enumerate(self.snapshot_records)
                    ),
                )
            self.snapshot = db.execute("SELECT name FROM ticket_snapshot").fetchone()[0]
            self.snapshot_records = [
                json.loads(data)
                for (data,) in db.execute(
                    "SELECT data FROM tickets WHERE snapshot_position IS NOT NULL "
                    "ORDER BY snapshot_position"
                )
            ]

    def reset_sequences(self):
        with self.lock:
            self.scripts = {
                name: deque(deepcopy(rows))
                for name, rows in self.initial_scripts.items()
            }

    def handle(self, request):
        with self.lock:
            if self.db_path is None:
                result = self._handle(request)
            else:
                with self._transaction() as db:
                    result = self._handle(request, db)
                    db.execute(
                        "INSERT INTO request_log "
                        "(method, path, handler_status, fault, created_ticket_id) "
                        "VALUES (?, ?, ?, ?, ?)",
                        (
                            request.method,
                            request.url.path,
                            result["status"],
                            result.get("fault"),
                            result.get("created_ticket_id"),
                        ),
                    )
            if result.get("created_ticket_id") is not None:
                self.side_effects += 1
            return result

    def _handle(self, request, db=None):
        self.calls += 1
        route = "/tickets" if request.url.path == "/tickets" else "/tickets/{id}"
        self.observed.append(
            {
                "method": request.method,
                "route": route,
                "request_id": request.headers.get("X-Request-ID"),
            }
        )
        headers = {
            "X-Request-ID": request.headers.get("X-Request-ID", "server-id"),
            "RateLimit-Remaining": "7",
            "RateLimit-Reset": "2000",
        }

        def reply(status, data=None, **extra):
            body = json.dumps(data).encode() if data is not None else b"{}"
            return {"status": status, "body": body, "headers": headers, **extra}

        if request.url.path == "/health":
            return reply(200, {"status": "ready"})
        auth = request.headers.get("Authorization", "")
        token = auth[7:] if auth.startswith("Bearer ") else ""
        principal = TOKENS.get(token)
        if principal is None:
            reason = (
                "expired_token"
                if token == "expired-demo-token"
                else "invalid_token"
            )
            headers["WWW-Authenticate"] = 'Bearer error="invalid_token"'
            return reply(401, {"error": reason})
        if request.method == "POST" and principal != "writer":
            return reply(403, {"error": "insufficient_permission"})
        if request.method not in {"GET", "POST"} or not request.url.path.startswith(
            "/tickets"
        ):
            return reply(404, {"error": "not_found"})
        action = (
            deepcopy(
                self.scripts.get(request.method + " " + route, deque()).popleft()
            )
            if self.scripts.get(request.method + " " + route)
            else {}
        )
        headers.update(action.get("headers", {}))
        if action.get("status", 200) >= 400:
            return reply(
                action["status"],
                {"error": "scripted"},
                delay=action.get("delay", 0),
                elapsed=action.get("elapsed", 0),
            )
        fault = action.get("error")
        if fault and fault != "post_commit_timeout":
            return reply(
                200,
                {},
                fault=fault,
                delay=action.get("delay", 0),
                elapsed=action.get("elapsed", 0),
            )
        created_ticket_id = None
        if request.method == "GET" and request.url.path == "/tickets":
            cursor = request.url.params.get("cursor")
            try:
                limit = int(request.url.params.get("limit", "2"))
                if not 1 <= limit <= 3:
                    raise ValueError()
                offset = 0
                if cursor:
                    snapshot, raw = cursor.rsplit(":", 1)
                    if snapshot != self.snapshot:
                        raise ValueError()
                    offset = int(raw)
                    if offset < 0 or offset > len(self.snapshot_records):
                        raise ValueError()
            except (ValueError, TypeError):
                return reply(400, {"error": "invalid_cursor_or_limit"})
            items = deepcopy(self.snapshot_records[offset : offset + limit])
            next_offset = offset + len(items)
            data = {
                "snapshot": self.snapshot,
                "items": items,
                "next_cursor": f"{self.snapshot}:{next_offset}"
                if next_offset < len(self.snapshot_records)
                else None,
            }
        elif request.method == "GET":
            ident = request.url.path.removeprefix("/tickets/")
            if db is None:
                data = deepcopy(self.tickets.get(ident))
            else:
                row = db.execute("SELECT data FROM tickets WHERE id = ?", (ident,)).fetchone()
                data = json.loads(row[0]) if row else None
            if data is None:
                return reply(404, {"error": "not_found"})
        elif request.url.path == "/tickets":
            try:
                value = json.loads(request.content)
                title = value["title"]
                if (
                    not isinstance(title, str)
                    or not title.strip()
                    or len(title) > 120
                ):
                    raise ValueError()
            except (ValueError, KeyError, TypeError):
                return reply(400, {"error": "invalid_title"})
            key = request.headers.get("Idempotency-Key")
            scope = (principal, request.method, request.url.path, key)
            digest = hashlib.sha256(
                json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
            ).hexdigest()
            previous = None
            if self.idempotency and key:
                if db is None:
                    previous = self.keys.get(scope)
                else:
                    row = db.execute(
                        "SELECT digest, response FROM idempotency_keys "
                        "WHERE principal = ? AND method = ? AND path = ? AND key = ?",
                        scope,
                    ).fetchone()
                    if row:
                        previous = (row[0], json.loads(row[1]))
            if previous is not None:
                previous_hash, ticket = previous
                if previous_hash != digest:
                    return reply(409, {"error": "key_payload_conflict"})
                data = deepcopy(ticket)
            else:
                ids = (
                    self.tickets
                    if db is None
                    else (row[0] for row in db.execute("SELECT id FROM tickets"))
                )
                ident = str(max((int(value) for value in ids if value.isdigit()), default=0) + 1)
                data = {"id": ident, "title": title, "status": "open"}
                created_ticket_id = ident
                if db is None:
                    self.tickets[ident] = deepcopy(data)
                    if self.idempotency and key:
                        self.keys[scope] = (digest, deepcopy(data))
                else:
                    body = json.dumps(data)
                    db.execute("INSERT INTO tickets (id, data) VALUES (?, ?)", (ident, body))
                    if self.idempotency and key:
                        db.execute(
                            "INSERT INTO idempotency_keys "
                            "(principal, method, path, key, digest, response) VALUES (?, ?, ?, ?, ?, ?)",
                            (*scope, digest, body),
                        )
        else:
            return reply(404, {"error": "not_found"})
        if "body" in action:
            data = deepcopy(action["body"])
        if action.get("schema") == "v2":
            if "items" in data:
                data["items"] = [
                    {
                        "ticket_id": row["id"],
                        "title": row["title"],
                        "status": row["status"],
                    }
                    for row in data["items"]
                ]
            elif "id" in data:
                data = {
                    "ticket_id": data["id"],
                    "title": data["title"],
                    "status": data["status"],
                }
        result = reply(
            201 if request.method == "POST" else 200,
            data,
            delay=action.get("delay", 0),
            elapsed=action.get("elapsed", 0),
            fault=fault,
        )
        if created_ticket_id is not None:
            result["created_ticket_id"] = created_ticket_id
        if action.get("malformed_json"):
            result["body"] = b"{not-json"
        return result

    def transport(self, clock=None):
        def handle(request):
            result = self.handle(request)
            if clock is not None:
                clock.advance(result.get("elapsed", 0))
            fault = result.get("fault")
            if fault:
                cls = {
                    "post_commit_timeout": httpx.ReadTimeout,
                    "read_timeout": httpx.ReadTimeout,
                    "connect_timeout": httpx.ConnectTimeout,
                    "write_timeout": httpx.WriteTimeout,
                    "pool_timeout": httpx.PoolTimeout,
                    "connect_error": httpx.ConnectError,
                }.get(fault, httpx.TransportError)
                raise cls("Scripted transport outcome", request=request)
            return httpx.Response(
                result["status"],
                content=result["body"],
                headers=result["headers"],
                request=request,
            )

        return httpx.MockTransport(handle)


def make_server(service=None, port=0, host="127.0.0.1"):
    service = TicketService() if service is None else service

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def serve(self):
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 <= length <= 8192:
                    raise ValueError()
                body = self.rfile.read(length) if length else b""
                request = httpx.Request(
                    self.command,
                    "http://course.local" + self.path,
                    headers=dict(self.headers),
                    content=body,
                )
                result = service.handle(request)
                delay = result.get("delay", 0)
                # Physical lost-response case: effect committed before response exceeds the client read timeout.
                if result.get("fault") == "post_commit_timeout":
                    delay = max(delay, 0.2)
                time.sleep(delay)
                if result.get("fault") and result["fault"] != "post_commit_timeout":
                    result = {
                        "status": 503,
                        "body": b'{"error":"transport_fixture_requires_mock"}',
                        "headers": {},
                    }
                self.send_response(result["status"])
                for key, value in result["headers"].items():
                    self.send_header(key, str(value))
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(result["body"])))
                self.end_headers()
                self.wfile.write(result["body"])
            except (BrokenPipeError, ConnectionResetError):
                pass
            except ValueError:
                self.send_error(400)

        do_GET = serve
        do_POST = serve

    server = ThreadingHTTPServer((host, port), Handler)
    server.daemon_threads = True
    return server, service


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=18806)
    parser.add_argument("--scenario", type=Path)
    parser.add_argument("--db", type=Path, help="SQLite file for tickets and request history")
    parser.add_argument("--tickets", type=Path, help="JSON list of fictional tickets")
    parser.add_argument("--host", default="127.0.0.1", help="Use 0.0.0.0 only inside a container network")
    args = parser.parse_args()
    scripts = json.loads(args.scenario.read_text()) if args.scenario else {}
    tickets = json.loads(args.tickets.read_text()) if args.tickets else None
    state = TicketService(scripts, tickets=tickets, db_path=args.db)
    server, _ = make_server(state, args.port, args.host)
    print(
        f"Fictional ticket simulator on {args.host}:{server.server_port}; Ctrl+C stops it",
        flush=True,
    )
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
