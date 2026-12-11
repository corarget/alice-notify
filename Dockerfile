FROM python:3.12-slim-bookworm

# Playwright's Node driver requires libatomic before installing Chromium.
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Сначала метаданные для кеша слоёв
COPY pyproject.toml README.md ./
COPY src ./src

RUN pip install --no-cache-dir ".[mcp,api,geo]"

# Регрессионные тесты авторизации должны проходить до сборки образа.
COPY tests ./tests
RUN python -m unittest discover -s tests -v

# Chromium + системные зависимости для гео-поиска с рейтингами (Playwright)
RUN playwright install --with-deps chromium

ENV PYTHONUNBUFFERED=1 \
    MCP_HOST=0.0.0.0 \
    MCP_PORT=8848 \
    MCP_PATH=/mcp \
    SESSION_CACHE_PATH=/data/.session.json

EXPOSE 8848

# healthcheck без токена (эндпоинт /healthz открыт)
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request,os; urllib.request.urlopen(f'http://127.0.0.1:{os.environ.get(\"MCP_PORT\",\"8848\")}/healthz').read()" || exit 1

CMD ["python", "-m", "alice_notify.mcp_remote"]
