"""Adapt a supplied healthy Compose model without altering its owners or state."""


def configure(model, *, host_port, volume_name):
    """Return an independent model for a local port or internal-only API."""
    raise NotImplementedError("Implement the changed deployment contract")
