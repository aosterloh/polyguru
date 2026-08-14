FROM python:3.11-slim

# Install Google Cloud SDK for BigQuery CLI operations
RUN apt-get update && apt-get install -y --no-install-recommends curl gnupg && \
    echo "deb [signed-by=/usr/share/keyrings/cloud.google.gpg] https://packages.cloud.google.com/apt cloud-sdk main" | tee -a /etc/apt/sources.list.d/google-cloud-sdk.list && \
    curl https://packages.cloud.google.com/apt/doc/apt-key.gpg | gpg --dearmor -o /usr/share/keyrings/cloud.google.gpg && \
    apt-get update && apt-get install -y google-cloud-sdk && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY . /app

ENV PORT=8080
ENV APP_PASSWORD=poly2026
ENV PROJECT_ID=aosterloh-cs-muc
ENV DATASET_ID=weathernext_demo
ENV LOCATION=EU

EXPOSE 8080

CMD ["python3", "server.py"]
