# S3 Workbench V1.0 container (Cached Demo; Live Analysis only when enabled by environment).
# Build context is filtered by .dockerignore (whitelist). No secrets are copied into the image:
# OPENAI_API_KEY, SEC_USER_AGENT and S3_LIVE_ACCESS_CODE_SHA256 come from the environment.
FROM python:3.13-slim

ENV PYTHONUTF8=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app/src \
    S3_VAR_DIR=/data \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

WORKDIR /app
COPY deploy/requirements-runtime.txt deploy/requirements-runtime.txt
RUN pip install --no-cache-dir -r deploy/requirements-runtime.txt

COPY . .
RUN useradd --create-home --uid 10001 s3 \
    && mkdir -p /data && chown s3:s3 /data
USER s3

# Review records, audit trail, budget ledger and Live runs persist here (mount a volume).
VOLUME ["/data"]
EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health',timeout=4).status==200 else 1)"

CMD ["python", "-m", "streamlit", "run", "app/streamlit_app.py", \
     "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
