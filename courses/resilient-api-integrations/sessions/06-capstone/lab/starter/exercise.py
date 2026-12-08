"""Complete single-owner policy composition, stable errors and safe diagnostics."""

from pathlib import Path
from crash_course_tools import load_module

LAB = Path(__file__).resolve().parents[1]
checkpoint = load_module(LAB / "checkpoint.py")
c = checkpoint.c


class IntegrationClient(checkpoint.Operations):
    def decode_ticket(self, value):
        return value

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
        **options,
    ):
        response = self.http.request(
            method, path, params=params, json=json, headers=headers
        )
        response.raise_for_status()
        value = response.json()
        return value if decoder is None else decoder(value)
