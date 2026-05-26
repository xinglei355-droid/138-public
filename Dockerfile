FROM postgres:15-bookworm

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

ENV DB_USER=expense_user
ENV DB_PASSWORD=password
ENV DB_NAME=expense_rules_db
ENV DATABASE_URL=postgresql://expense_user:password@localhost:5432/expense_rules_db
ENV TEST_DATABASE_URL=postgresql://expense_user:password@localhost:5432/expense_rules_db_test
ENV JWT_SECRET_KEY=dev-secret-key-change-in-production
ENV JWT_ALGORITHM=HS256
ENV JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440
ENV MOCK_API_KEY=expense-service-mock-key-2024

RUN apt-get update && apt-get install -y \
    python3.11 \
    python3-pip \
    python3.11-venv \
    gcc \
    libpq-dev \
    git \
    && rm -rf /var/lib/apt/lists/*

RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.11 1

WORKDIR /app

COPY requirements.txt .
COPY requirements-dev.txt .
RUN python3 -m pip install --break-system-packages --no-cache-dir -r requirements.txt
RUN python3 -m pip install --break-system-packages --no-cache-dir -r requirements-dev.txt

COPY app/ ./app/
COPY migrations/ ./migrations/
COPY tests/ ./tests/
COPY alembic.ini .
COPY pytest.ini .
COPY start.sh .

RUN chmod +x start.sh

RUN git config --global init.defaultBranch main
RUN git config --global user.email "dev@example.com"
RUN git config --global user.name "Developer"

RUN git init
RUN git add .
RUN git commit -m "Initial baseline"

EXPOSE 8000

CMD ["/app/start.sh"]
