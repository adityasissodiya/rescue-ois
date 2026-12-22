FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
# iproute2 provides `tc`, which scripts/inject-partition.sh uses to cut a link.
# It needs CAP_NET_ADMIN; see syncd.cap_add in edge/docker-compose.yml.
RUN apt-get update \
    && apt-get install -y --no-install-recommends iproute2 \
    && rm -rf /var/lib/apt/lists/*
COPY pyproject.toml .
RUN pip install --no-cache-dir .
COPY src/ src/
EXPOSE 8000
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
