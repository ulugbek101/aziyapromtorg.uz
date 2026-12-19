FROM node:22-alpine AS tailwind

WORKDIR /app

COPY package.json package-lock.json tailwind.config.js ./
RUN npm ci --no-audit --no-fund

COPY . .
RUN npm run build

FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .

RUN apt-get update \
 && apt-get install -y --no-install-recommends libpq5 \
 && python -m pip install --upgrade pip --root-user-action=ignore \
 && python -m pip install --no-cache-dir -r requirements.txt --root-user-action=ignore \
 && rm -rf /var/lib/apt/lists/*

COPY . .
COPY --from=tailwind /app/static-dev/css/tailwind.css static-dev/css/tailwind.css

EXPOSE 8000 8001

CMD ["gunicorn", "PROJECT.wsgi:application", \
     "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "60", \
     "--access-logfile", "-", "--error-logfile", "-"]
