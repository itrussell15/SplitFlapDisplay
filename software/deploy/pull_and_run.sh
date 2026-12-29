#!/bin/bash
set -euo pipefail

ENV_FILE="/home/isaac/SplitFlapDisplay/software/deploy/.env.deployment"
CONTAINER_NAME="split-flap"
IMAGE_NAME="itrussell15/split-flapp:latest"
SERIAL_PORT="/dev/serial-dongle"

if [[ ! -f "$ENV_FILE" ]]; then
  echo "Environment file not found: $ENV_FILE" >&2
  exit 1
fi

echo "Pulling latest image from Docker Hub..."
docker pull "$IMAGE_NAME"

echo "Using environment file: $ENV_FILE"

# Stop and remove the existing container, if present.
docker stop "$CONTAINER_NAME" >/dev/null 2>&1 || true
docker rm -f "$CONTAINER_NAME" >/dev/null 2>&1 || true

echo "Starting container..."
docker run -d \
  --name "$CONTAINER_NAME" \
  --restart unless-stopped \
  --env-file "$ENV_FILE" \
  --publish "8111:8111" \
  --volume "split_flap:/data" \
  --device "${SERIAL_PORT}:${SERIAL_PORT}" \
  "$IMAGE_NAME"