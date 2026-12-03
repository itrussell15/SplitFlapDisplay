#!/bin/sh
set -eu

MOCK_MODE=${MOCK_MODE:-false}

cleanup() {
    if [ -n "${APP_PID:-}" ]; then
        kill "$APP_PID" 2>/dev/null || true
    fi
    if [ -n "${MOCK_PID:-}" ]; then
        kill "$MOCK_PID" 2>/dev/null || true
    fi
    if [ -n "${SOCAT_PID:-}" ]; then
        kill "$SOCAT_PID" 2>/dev/null || true
    fi
}
trap 'cleanup; exit 143' INT TERM
trap 'cleanup' EXIT

if [ "$MOCK_MODE" = "true" ] || [ "$MOCK_MODE" = "1" ]; then
    echo "Starting internal mock serial devices"
    rm -f /tmp/vcom_host /tmp/vcom_firmware

    socat -d -d \
        PTY,link=/tmp/vcom_host,raw,echo=0 \
        PTY,link=/tmp/vcom_firmware,raw,echo=0 &
    SOCAT_PID=$!

    i=0
    while [ ! -e /tmp/vcom_host ] || [ ! -e /tmp/vcom_firmware ]; do
        i=$((i + 1))
        if [ "$i" -ge 100 ]; then
            echo "Timed out waiting for mock serial PTYs" >&2
            exit 1
        fi
        sleep 0.02
    done

    python control/mock/mock_drive_firmware.py &
    MOCK_PID=$!

    export DISP_USB_PORT=/tmp/vcom_host
    echo "Mock serial bridge ready at $DISP_USB_PORT"
fi

"$@" &
APP_PID=$!
set +e
wait "$APP_PID"
status=$?
set -e
exit "$status"
