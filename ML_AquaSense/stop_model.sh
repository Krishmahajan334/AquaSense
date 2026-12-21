#!/usr/bin/env bash

# ==========================================================
# AquaSense ML Model Studio - Stop Script
# ==========================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT=8501
PID_FILE="$SCRIPT_DIR/.streamlit_app.pid"

STOPPED=false

# 1. Stop by PID file if present
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "🛑 Stopping AquaSense ML Studio (PID: $PID)..."
        kill "$PID" 2>/dev/null
        sleep 1
        # Force kill if still lingering
        if ps -p "$PID" > /dev/null 2>&1; then
            kill -9 "$PID" 2>/dev/null
        fi
        STOPPED=true
    fi
    rm -f "$PID_FILE"
fi

# 2. Check any remaining process bound to port 8501
PORT_PID=$(lsof -ti :$PORT)
if [ -n "$PORT_PID" ]; then
    echo "🛑 Terminating remaining process on port $PORT (PID: $PORT_PID)..."
    kill -9 $PORT_PID 2>/dev/null
    STOPPED=true
fi

# 3. Kill any stray streamlit instances running app_demo.py
STRAY_PIDS=$(pgrep -f "streamlit run .*app_demo.py")
if [ -n "$STRAY_PIDS" ]; then
    echo "🛑 Terminating lingering app_demo instances (PIDs: $STRAY_PIDS)..."
    kill -9 $STRAY_PIDS 2>/dev/null
    STOPPED=true
fi

if [ "$STOPPED" = true ]; then
    echo "✅ AquaSense ML Studio has been stopped."
else
    echo "ℹ️  AquaSense ML Studio was not running."
fi
