#!/usr/bin/env bash

# ==========================================================
# AquaSense ML Model Studio - Restart Script
# ==========================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "🔄 Restarting AquaSense ML Model Studio..."
"$SCRIPT_DIR/stop_model.sh"
sleep 1
"$SCRIPT_DIR/start_model.sh"
