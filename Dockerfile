# Stage 1: Build frontend
FROM node:20-alpine AS frontend-builder

WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

# Stage 2: Python backend
FROM python:3.11-slim AS backend

WORKDIR /app

COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY image_gen_agent/ ./image_gen_agent/

ENV PYTHONPATH=/app

EXPOSE 8001

CMD ["python3", "-m", "uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8001"]

# Stage 3: Nginx + Backend combined (for single-container deployment)
FROM python:3.11-slim AS combined

WORKDIR /app

RUN apt-get update && \
    apt-get install -y --no-install-recommends nginx curl && \
    rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./backend/
COPY image_gen_agent/ ./image_gen_agent/
COPY nginx.combined.conf /etc/nginx/nginx.conf
COPY --from=frontend-builder /app/frontend/dist /usr/share/nginx/html

ENV PYTHONPATH=/app

EXPOSE 80 8001

CMD nginx && python3 -m uvicorn backend.main:app --host 0.0.0.0 --port 8001
