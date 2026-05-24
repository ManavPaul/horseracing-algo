#!/bin/bash
# ─────────────────────────────────────────────────────────────────────────────
# Horse Racing Algorithm — Server Setup Script
# Run once on a fresh server (Ubuntu/Debian) or local machine
# ─────────────────────────────────────────────────────────────────────────────
set -e

echo "🏇 Horse Racing Algorithm — Setup"
echo "──────────────────────────────────"

# Python deps
echo "→ Installing Python dependencies..."
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
deactivate
cd ..

# Frontend deps + build
echo "→ Installing frontend dependencies..."
cd frontend
npm install --silent
echo "→ Building frontend..."
npm run build
cd ..

# Copy env template if no .env exists
if [ ! -f backend/.env ]; then
  cp backend/.env.example backend/.env
  echo "→ Created backend/.env — add your OPENWEATHER_API_KEY"
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "To run:"
echo "  cd backend && source .venv/bin/activate && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo "  OR with Docker:"
echo "  docker compose up --build"
echo ""
echo "App will be at http://localhost:8000"
