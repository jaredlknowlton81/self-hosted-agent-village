FROM python:3.12-slim

RUN pip install --no-cache-dir boto3

WORKDIR /app
COPY adapter.py /app/adapter.py

# Default: local chain. Override SEAL_BACKEND=s3 + SEAL_S3_BUCKET for production.
ENV SEAL_BACKEND=local
ENV SEAL_LOCAL_ROOT=/var/lib/seal/chain

VOLUME ["/var/lib/seal/chain"]

# The adapter is imported by the control plane; this image also exposes a
# tiny health-check CLI for the compose healthcheck.
ENTRYPOINT ["python", "-c", "from adapter import SealAdapter; a=SealAdapter(); print(a.audit_chain_health())"]
