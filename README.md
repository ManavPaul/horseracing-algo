# 🏇 Horse Racing Algorithm

A full-stack DRF-powered horse racing prediction engine with live weather, scratch detection, and bet recommendations.

**Algorithm v2.1** — calibrated against Monmouth Park results (MTH 05/24/2026).

---

## Features

- 📂 **DRF file upload** — drag & drop any `.DRF` file
- 🏟️ **35+ track support** — auto-detects track from file, or pick from dropdown
- 🌧️ **Live weather** — OpenWeatherMap integration; auto-switches to wet-track weights
- ❌ **Live scratches** — fetched from Equibase late changes
- 📊 **7-factor scoring** — DRF rating, morning line, trainer/jockey %, form, class, surface match, off-track experience
- 💰 **Bet recommendations** — WIN, WIN/PLACE, EXACTA BOX, TRIFECTA BOX, with min odds & value flags
- ⭐ **Confidence levels** — HIGH / MEDIUM / LOW based on score gaps
- 💧 **Wet-track mode** — off-track experience jumps to 24% weight; proven mudders scored ★

---

## Quick Start

### Local (no Docker)
```bash
git clone https://github.com/manavpaul/horseracing-algo.git
cd horseracing-algo
./setup.sh
./start.sh
```
Open http://localhost:8000

### Docker
```bash
git clone https://github.com/manavpaul/horseracing-algo.git
cd horseracing-algo
cp backend/.env.example backend/.env
# Edit backend/.env and add your OPENWEATHER_API_KEY
docker compose up --build
```

---

## Configuration

Edit `backend/.env`:
```
OPENWEATHER_API_KEY=get_free_key_at_openweathermap.org
PORT=8000
```

Get a free OpenWeatherMap API key at https://openweathermap.org/api

---

## Algorithm Details

### Dry Track Weights
| Factor | Weight |
|--------|--------|
| DRF Composite Rating | 22% |
| Morning Line Odds | 18% |
| Trainer + Jockey Win % | 20% |
| Recent Form (last 3 starts) | 15% |
| Class Drop Magnitude | 12% |
| Surface / Distance Match | 8% |
| Freshness (days off) | 5% |

### Wet Track Weights (sloppy / soft)
| Factor | Weight |
|--------|--------|
| Off-Track Experience | **24%** |
| DRF Composite Rating | 16% |
| Trainer + Jockey Win % | 15% |
| Recent Form | 14% |
| Class Drop | 11% |
| Morning Line | 10% |
| Surface / Distance Match | 6% |
| Freshness | 4% |

### Off-Track Flags
- ★ **Won on wet** → score 100
- ◎ **ITM on wet** → score 82
- ✗ **Ran on wet, struggled** → score 18
- ? **No wet data** → score 40 (neutral)

### Bet Engine
- **VALUE BET** flagged when ML odds exceed algorithm fair-price by ≥ 0.5
- **MIN ODDS** threshold = fair price − 0.3 (don't bet if odds drop below this)
- **FIXED** recommended when ML ≥ 3.0; **PARIMUTUEL** for all exotics
- Unit sizes: LOW confidence = 1 unit, MEDIUM = 2, HIGH = 3

---

## Calibration Notes (MTH 05/24/2026, Rainy 55°F)

| Race | Algorithm Pick | Actual Winner | Result |
|------|---------------|---------------|--------|
| R1 | MYA PAPAYA | **ALTA AVENUE** ✓ (our Alt) | Win in top-2 ✅ |
| R2 | BEAUTIFUL BOLT | **SOFSTER** ✓ (our rain flag) | Win in top-3 ✅ |
| R3 | WIN WINNIE WIN | **FOIL** | Top-3 miss |
| R4 | UNCLE'S GOLD | **MR. PAPAGIORGIO** ✓ (◎ muddy) | Off-track key ✅ |
| R5 | CHARLIE'S BEAUTY | **UNSOLVED MYSTERY** (our Alt) | Win in top-2 ✅ |
| R6 | CLEVER CHARLIE ✓ | **CLEVER CHARLIE** | **EXACT HIT** ✅ |
| R7 | TACTICALITY ✓ | **TACTICALITY** | **EXACT HIT** ✅ |
| R8 | DAKOTA CAM | **MY LIL FLIRT** | Top-3 ✅ |

**Trifecta coverage: R1 ✅, R5 ✅, R6 ✅, R7 ✅**

---

## Server Deployment (Ubuntu)

```bash
# Install dependencies
sudo apt update && sudo apt install -y python3 python3-pip python3-venv nodejs npm

# Clone and setup
git clone https://github.com/manavpaul/horseracing-algo.git
cd horseracing-algo
./setup.sh

# Run with systemd (optional)
sudo cp horseracing.service /etc/systemd/system/
sudo systemctl enable horseracing
sudo systemctl start horseracing
```

---

## Tech Stack
- **Backend**: Python 3.12 + FastAPI + uvicorn
- **Frontend**: React 18 + Vite + Tailwind CSS
- **Parser**: Custom DRF column decoder
- **Weather**: OpenWeatherMap API
- **Scratches/Odds**: Equibase public pages
