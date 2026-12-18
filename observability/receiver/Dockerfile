ARG BASE_IMAGE=python:3.14.11-slim-bookworm@sha256:b295aff0442bf828c71e01c8e6f4eab2076635fd84acc31099132efda6baffb7
FROM ${BASE_IMAGE}
ARG TARGETARCH
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/opt/productcoach/tools
COPY wheels/ /wheels/
COPY requirements-amd64.lock requirements-arm64.lock /build/
RUN --network=none python -m pip install --no-cache-dir --no-index --require-hashes --find-links=/wheels -r /build/requirements-${TARGETARCH}.lock
COPY productcoach/ /opt/productcoach/
COPY receiver/ /opt/receiver/
WORKDIR /opt/receiver
USER 65532:65532
CMD ["gunicorn", "-c", "gunicorn.conf.py", "app:application"]
