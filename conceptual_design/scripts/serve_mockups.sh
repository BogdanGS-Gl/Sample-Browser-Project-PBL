#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
MOCKUPS_DIR="$SCRIPT_DIR/../conceptual_design/mockups"
PORT="${1:-8765}"
echo "Serving mockups at: http://127.0.0.1:${PORT}/sample_browser_mockup_suite.html"
echo "HTTP origin enables live YouTube IFrame playback and auto-looping without file:// Error 153."
exec python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$MOCKUPS_DIR"
