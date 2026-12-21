#!/usr/bin/env bash

# ==========================================================
# AquaSense ML Model Studio - Start Script
# ==========================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT=8501
PID_FILE="$SCRIPT_DIR/.streamlit_app.pid"
LOG_FILE="$SCRIPT_DIR/app_demo.log"

# Check if already running
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "⚠️  AquaSense ML Studio is already running (PID: $PID) at http://localhost:$PORT"
        exit 0
    else
        rm -f "$PID_FILE"
    fi
fi

# Also check if any process is already listening on port 8501
OCCUPIED_PID=$(lsof -ti :$PORT)
if [ -n "$OCCUPIED_PID" ]; then
    echo "⚠️  Port $PORT is already in use by process $OCCUPIED_PID."
    echo "   Use ./stop_model.sh or ./restart_model.sh to reset it."
    exit 1
fi

echo "🚀 Starting AquaSense ML Model Demo Studio on port $PORT..."
nohup streamlit run "$SCRIPT_DIR/app_demo.py" \
    --server.headless=true \
    --server.port=$PORT \
    > "$LOG_FILE" 2>&1 &

APP_PID=$!
echo $APP_PID > "$PID_FILE"

# Wait a brief moment to confirm launch
sleep 2
if ps -p "$APP_PID" > /dev/null 2>&1; then
    echo "✅ AquaSense ML Studio started successfully!"
    echo "🌐 Access URL: http://localhost:$PORT"
    echo "📄 Log file:   $LOG_FILE"
    echo "🆔 PID:        $APP_PID"
else
    echo "❌ Failed to start AquaSense ML Studio. Check $LOG_FILE for details."
    rm -f "$PID_FILE"
    exit 1
fi
