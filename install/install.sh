#!/usr/bin/env bash
# Install software-copyright skill for your AI coding assistant
# Usage: curl -sL <url>/install.sh | bash
#   or:  bash install.sh [--platform codex|claude-code|comate|trae]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# Determine python command
if command -v python3 &>/dev/null; then
    PYTHON=python3
elif command -v python &>/dev/null; then
    PYTHON=python
else
    echo "Error: Python 3 is required but not found." >&2
    exit 1
fi

exec "$PYTHON" "$SCRIPT_DIR/install.py" "$@"
