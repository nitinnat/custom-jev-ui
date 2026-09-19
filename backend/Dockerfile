FROM python:3.12-slim
WORKDIR /app
ENV PYTHONPATH=/app
RUN pip install --no-cache-dir poetry==2.1.4
COPY pyproject.toml poetry.lock* ./
RUN poetry config virtualenvs.create false && poetry install --no-root --no-interaction
COPY custom_jev_ui ./custom_jev_ui
COPY tests ./tests
CMD ["poetry", "run", "uvicorn", "custom_jev_ui.api:app", "--host", "0.0.0.0", "--port", "8000"]
