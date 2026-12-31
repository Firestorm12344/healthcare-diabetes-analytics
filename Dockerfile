FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY requirements-etl.txt .
RUN pip install --no-cache-dir -r requirements-etl.txt
COPY pipeline/ pipeline/
COPY sql/ sql/
COPY tests/ tests/
CMD ["python", "-m", "pipeline.main"]
