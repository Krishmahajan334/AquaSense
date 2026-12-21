#!/usr/bin/env bash

# ==============================================================================
# AquaSense Main Dashboard & ML Gateway - Restart Script (macOS / Linux)
# ==============================================================================

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🔄 Restarting AquaSense Integrated Dashboard & ML Backend..."
"$ROOT_DIR/stop_dashboard.sh"
sleep 1
"$ROOT_DIR/start_dashboard.sh"
