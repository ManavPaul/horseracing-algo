#!/bin/bash
# Quick start — assumes setup.sh has already been run
set -e
cd "$(dirname "$0")/backend"
source .venv/bin/activate
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
