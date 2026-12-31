FROM python:3.14-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src src
COPY sql sql

# Descarga y valida, carga en PostgreSQL y muestra las consultas
CMD ["sh", "-c", "python -m src && python -m src.bd cargar && python -m src.bd consultas"]
