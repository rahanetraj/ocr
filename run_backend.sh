#!/bin/bash
# Shortcut: run backend in dev mode (hot-reload)
set -e
cd "$(dirname "$0")/backend"
pip install -r requirements.txt -q
cp .env.example .env 2>/dev/null || true
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
