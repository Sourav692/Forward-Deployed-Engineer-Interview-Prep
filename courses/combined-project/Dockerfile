# One image for every combined-project service; Compose selects the command.
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.12.13 /uv /usr/local/bin/uv
WORKDIR /workspace
COPY pyproject.toml uv.lock ./
COPY courses/crash-course-kit/src/ courses/crash-course-kit/src/
RUN uv sync --locked --group docker --group integrations --no-dev
COPY courses/ courses/
RUN useradd --uid 10001 --create-home learner && mkdir /exchange && chown 10001:10001 /exchange
ENV PATH="/workspace/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 10001:10001
