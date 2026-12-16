#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -e "$HOME/py313/python3" ]; then
    mkdir -p "$HOME/py313"
    ln -sf /usr/bin/python3.13 "$HOME/py313/python3"
fi

pkill -f "[g]g --runtime python" || true

PATH="$HOME/py313:$PATH" nohup ./gg --runtime python --modules . --port 8080 --httpPort 8081 --GV > gg.log 2>&1 < /dev/null &
echo "Graftcode gateway started (PID $!). Logs: gg.log"
