#!/usr/bin/env bash
# Compatibility entry point; use scaffold.py directly where Bash is unavailable.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec python3 "$SCRIPT_DIR/scaffold.py" "$@"
