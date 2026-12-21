#!/usr/bin/env bash

# ==============================================================================
# AquaSense Main Dashboard & ML Gateway - Start Script (macOS / Linux)
# ==============================================================================

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/simple_mockup/backend"
PORT=5050
PID_FILE="$ROOT_DIR/.aquasense_dashboard.pid"
LOG_FILE="$ROOT_DIR/dashboard_backend.log"

echo "========================================================"
echo " 💧 AquaSense Main Dashboard & ML Logic Gateway"
echo "========================================================"

# Check if PID file indicates it is already running
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p "$PID" > /dev/null 2>&1; then
        echo "⚠️  AquaSense Dashboard is already running (PID: $PID) at http://localhost:$PORT"
        exit 0
    else
        rm -f "$PID_FILE"
    fi
fi

# Check if port 5050 is already occupied
OCCUPIED_PID=$(lsof -ti :$PORT)
if [ -n "$OCCUPIED_PID" ]; then
    echo "⚠️  Port $PORT is currently used by PID $OCCUPIED_PID."
    echo "   Running cleanup or use ./stop_dashboard.sh..."
    kill -9 $OCCUPIED_PID 2>/dev/null
    sleep 1
fi

echo "🚀 Starting AquaSense Integrated Backend Server..."
nohup python3 "$BACKEND_DIR/server.py" > "$LOG_FILE" 2>&1 &
SERVER_PID=$!
echo $SERVER_PID > "$PID_FILE"

# Wait a brief moment to verify server startup
sleep 2

if ps -p "$SERVER_PID" > /dev/null 2>&1; then
    echo "✅ AquaSense Server started successfully (PID: $SERVER_PID)!"
    echo "🌐 Dashboard URL:    http://localhost:$PORT"
    echo "📊 ML Analytics URL: http://localhost:$PORT/analytics.html"
    echo "📄 Server Logs:      $LOG_FILE"
    
    # Optionally open browser if GUI session is active
    if command -v open >/dev/null 2>&1; then
        open "http://localhost:$PORT"
    elif command -v xdg-open >/dev/null 2>&1; then
        xdg-open "http://localhost:$PORT"
    fi
else
    echo "❌ Failed to start AquaSense Dashboard. Showing log excerpt:"
    tail -n 20 "$LOG_FILE"
    rm -f "$PID_FILE"
    exit 1
fi
