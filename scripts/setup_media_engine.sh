#!/usr/bin/env bash
# Isolated CPU media engine. Run explicitly; never invoked by a web request.
# Pass --asr to also install the optional offline speech recognizer used by tests.
set -euo pipefail
cd "$(dirname "$0")/.."
uv sync --project engines/media --locked
engines/media/.venv/bin/python scripts/download_media_models.py "$@"
