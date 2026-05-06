FROM postgres:15-bookworm

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    python3-venv \
    python3-dev \
    libpq-dev \
    gcc \
    git \
    && rm -rf /var/lib/apt/lists/*

RUN ln -sf /usr/bin/python3 /usr/bin/python

ENV POSTGRES_DB=mdm_db
ENV POSTGRES_USER=mdm_user
ENV POSTGRES_PASSWORD=mdm_password
ENV DB_NAME=mdm_db
ENV DB_USER=mdm_user
ENV DB_PASSWORD=mdm_password
ENV DB_HOST=localhost
ENV DB_PORT=5432
ENV DEBUG=True
ENV SECRET_KEY=django-insecure-mdm-dev-key-2024
ENV ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0

COPY requirements.txt .
RUN pip install --no-cache-dir --break-system-packages -r requirements.txt

COPY . .

RUN git init && \
    git config user.email "docker@localhost" && \
    git config user.name "Docker" && \
    git add . && \
    git commit -m "Initial commit"

RUN chmod +x /app/start.sh

RUN mkdir -p /var/lib/postgresql/data /var/log/postgresql && \
    chown -R postgres:postgres /var/lib/postgresql /var/log/postgresql

EXPOSE 8000

CMD ["/app/start.sh"]