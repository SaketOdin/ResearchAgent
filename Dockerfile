FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Since this is a CLI tool, we might want to pass arguments.
# For Azure Container Apps 'Job', this is fine.
# For a 'Service', we would need a web server (FastAPI).
# Keeping it simple for now as a script runner.

ENTRYPOINT ["python", "main.py"]
