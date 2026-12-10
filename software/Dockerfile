FROM python:3.14-slim

RUN apt-get update \
    && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /software

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN chmod +x /software/docker-entrypoint.sh

ENV PORT=8111
EXPOSE 8111

ENTRYPOINT ["/software/docker-entrypoint.sh"]
CMD ["uvicorn", "app.main:app", "--env-file", "/software/.env.example", "--host", "0.0.0.0", "--port", "8111"]
