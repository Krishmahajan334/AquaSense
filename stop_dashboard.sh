#!/usr/bin/env bash

# ==============================================================================
# AquaSense Main Dashboard & ML Gateway - Stop Script (macOS / Linux)
# ==============================================================================

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT=5050
PID_FILE="$ROOT_DIR/.aquasense_dashboard.pid"

STOPPED=false

echo "========================================================"
echo " 🛑 Stopping AquaSense Main Dashboard & ML Gateway..."
echo "========================================================"

# 1. Stop by recorded PID
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "Killing AquaSense server process (PID: $PID)..."
        kill "$PID" 2>/dev/null
        sleep 1
        if ps -p "$PID" > /dev/null 2>&1; then
            kill -9 "$PID" 2>/dev/null
        fi
        STOPPED=true
    fi
    rm -f "$PID_FILE"
fi

# 2. Stop any process still holding port 5050
PORT_PID=$(lsof -ti :$PORT)
if [ -n "$PORT_PID" ]; then
    echo "Stopping remaining process on port $PORT (PID: $PORT_PID)..."
    kill -9 $PORT_PID 2>/dev/null
    STOPPED=true
fi

# 3. Stop any stray python server.py instances in simple_mockup
STRAY_PIDS=$(pgrep -f "python.*simple_mockup/backend/server.py")
if [ -n "$STRAY_PIDS" ]; then
    echo "Stopping stray backend instances (PIDs: $STRAY_PIDS)..."
    kill -9 $STRAY_PIDS 2>/dev/null
    STOPPED=true
fi

if [ "$STOPPED" = true ]; then
    echo "✅ AquaSense Dashboard stopped successfully."
else
    echo "ℹ️  AquaSense Dashboard was not running."
fi
