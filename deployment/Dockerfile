FROM python:3.12-slim@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    MLFLOW_DISABLE_TELEMETRY=true DO_NOT_TRACK=1 DVC_NO_ANALYTICS=true \
    FASTMCP_CHECK_FOR_UPDATES=off LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false
WORKDIR /opt/energy
COPY requirements.lock requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.lock
COPY app ./app
COPY scripts ./scripts
USER 10001:10001
EXPOSE 8011
ENTRYPOINT ["python", "-m", "scripts.operations.runtime"]
