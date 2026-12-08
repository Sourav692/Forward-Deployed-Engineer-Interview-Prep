FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.12.13 /uv /usr/local/bin/uv
WORKDIR /workspace
COPY pyproject.toml uv.lock ./
COPY courses/crash-course-kit/src/ courses/crash-course-kit/src/
RUN uv sync --locked --group docker --no-dev
COPY courses/docker-for-ai-engineers/sessions/03-networking-storage/lab/ courses/docker-for-ai-engineers/sessions/03-networking-storage/lab/
RUN mkdir /protected && chmod 555 /protected && useradd --uid 10001 --create-home learner
ENV PATH="/workspace/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
USER 10001:10001
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--app-dir", "courses/docker-for-ai-engineers/sessions/03-networking-storage/lab", "--host", "0.0.0.0", "--port", "8000"]
