# Generated from solutions/02_a_small_reusable_client.ipynb. Do not edit.

import time
import httpx
from integrations_course import c

class ClientShell:
    def __init__(
            self,
            base_url,
            token,
            *,
            transport=None,
            clock=time.monotonic,
            timeouts=None,
            principal="course-writer",
        ):
            url = httpx.URL(base_url)
            if (
                url.scheme not in {"http", "https"}
                or not url.host
                or url.username
                or url.password
                or url.query
                or url.fragment
            ):
                raise ValueError("Use an HTTP(S) base URL")
            if (
                not isinstance(token, str)
                or not token
                or not token.isascii()
                or any(ch.isspace() for ch in token)
            ):
                raise ValueError("Use a nonempty bearer token without whitespace")
            c.request_id(principal)
            self.clock = clock
            self.phase_limits = c.timeout_values(timeouts)
            self.principal = principal
            self.http = httpx.Client(
                base_url=base_url,
                headers={"Authorization": f"Bearer {token}"},
                timeout=httpx.Timeout(**self.phase_limits),
                transport=transport,
                trust_env=False,
                follow_redirects=False,
                limits=httpx.Limits(max_connections=4),
            )

    def __enter__(self):
            return self

    def __exit__(self, *args):
            self.close()

    def send_raw(
            self, method, path, *, timeout, request_id, params=None, json=None, headers=None
        ):
            if self.http.is_closed:
                raise c.LegacyUnavailable("Client is closed")
            c.relative_path(path)
            return self.http.request(
                method,
                path,
                params=params,
                json=json,
                headers=c.outgoing_headers(request_id, headers),
                timeout=c.phase_timeout(self.phase_limits, timeout),
            )

    def get_json(self, path, **options):
            return self.request_json("GET", path, **options)

class TicketClient(ClientShell):
    def close(self):
            self.http.close()

    def request_json(
            self,
            method,
            path,
            *,
            request_id=None,
            budget=5,
            decoder=None,
            params=None,
            json=None,
            headers=None,
            **policy,
        ):
            trace = c.request_id(request_id)
            deadline = self.clock() + c.positive(budget, "budget")
            remaining = deadline - self.clock()
            if remaining <= 0:
                raise c.LegacyBudgetExceeded("No budget remains", request_id=trace)
            try:
                response = self.send_raw(
                    method,
                    path,
                    timeout=remaining,
                    request_id=trace,
                    params=params,
                    json=json,
                    headers=headers,
                )
            except httpx.TimeoutException:
                raise c.LegacyTimeout(
                    "Transport phase timed out", attempts=1, request_id=trace
                ) from None
            except httpx.HTTPError:
                raise c.LegacyUnavailable(
                    "Transport failed", attempts=1, request_id=trace
                ) from None
            if self.clock() >= deadline:
                raise c.LegacyBudgetExceeded(
                    "Operation finished too late", attempts=1, request_id=trace
                )
            if not 200 <= response.status_code < 300:
                raise c.status_error(response.status_code, request_id=trace)
            try:
                value = c.json_object(response)
                value = value if decoder is None else decoder(value)
            except c.LegacyBadResponse as error:
                error.request_id = trace
                error.attempts = 1
                raise
            if self.clock() >= deadline:
                raise c.LegacyBudgetExceeded(
                    "Response validation finished too late", attempts=1, request_id=trace
                )
            return value

    def get_ticket(self, ident, **options):
            return self.request_json(
                "GET", "/tickets/" + c.ticket_id(ident), decoder=c.ticket, **options
            )
