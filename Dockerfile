FROM python:3.12.8-slim
WORKDIR /app
COPY pyproject.toml requirements.txt ./
COPY src ./src
COPY sample_data ./sample_data
RUN pip install --no-cache-dir --no-deps .
CMD ["python", "-m", "voiceguard.cli", "sample_data/calls.jsonl"]
