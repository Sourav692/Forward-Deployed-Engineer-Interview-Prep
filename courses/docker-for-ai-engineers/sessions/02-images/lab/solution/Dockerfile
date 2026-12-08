FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.12.13 /uv /usr/local/bin/uv
WORKDIR /workspace
COPY pyproject.toml uv.lock ./
COPY courses/crash-course-kit/src/ courses/crash-course-kit/src/
RUN uv sync --locked --group docker --no-dev
COPY courses/docker-for-ai-engineers/sessions/02-images/lab/ courses/docker-for-ai-engineers/sessions/02-images/lab/
ENV PATH="/workspace/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN useradd --uid 10001 --create-home learner
USER 10001:10001
EXPOSE 8000
CMD ["python", "courses/docker-for-ai-engineers/sessions/02-images/lab/launcher.py"]
