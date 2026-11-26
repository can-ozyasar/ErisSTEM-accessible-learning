FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends python3 python3-louis liblouis-data && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY pyproject.toml constraints-pilot.txt ./
RUN pip install --no-cache-dir -c constraints-pilot.txt .
COPY app ./app
COPY migrations ./migrations
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
