"""
Horse Racing Algorithm API — FastAPI backend
"""

from __future__ import annotations

import os
import asyncio
from datetime import date
from collections import defaultdict
from typing import List, Optional
from pathlib import Path

from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

from .models import AnalysisResponse, RaceResult, ScoredHorse, WeatherData
from .drf_parser import parse_drf
from .algorithm import rank_field, build_bet_recommendations
from .weather_service import fetch_weather, is_wet as weather_is_wet
from .live_data import fetch_scratches, fetch_live_odds, fetch_track_condition
from .tracks import get_track, all_track_options

app = FastAPI(title="Horse Racing Algorithm API", version="2.1.0")

# ── CORS ─────────────────────────────────────────────────────────────────────
origins = [
    os.getenv("FRONTEND_ORIGIN", "http://localhost:5173"),
    "http://localhost:3000",
    "http://localhost:8000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Serve built React frontend ─────────────────────────────────────────────
FRONTEND_DIST = Path(__file__).parent.parent.parent / "frontend" / "dist"
if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIST / "assets")), name="assets")

    @app.get("/", include_in_schema=False)
    async def serve_spa():
        return FileResponse(str(FRONTEND_DIST / "index.html"))

    @app.get("/{catchall:path}", include_in_schema=False)
    async def serve_spa_routes(catchall: str):
        fp = FRONTEND_DIST / catchall
        if fp.exists() and fp.is_file():
            return FileResponse(str(fp))
        return FileResponse(str(FRONTEND_DIST / "index.html"))


# ── API routes ────────────────────────────────────────────────────────────────

@app.get("/api/tracks")
async def list_tracks():
    """Return all supported track codes and names for the dropdown."""
    return all_track_options()


@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze(
    file: UploadFile = File(...),
    track_code: Optional[str] = Form(None),
    manual_wet: Optional[bool] = Form(None),
):
    """
    Main endpoint.
    Accepts a DRF file upload + optional track override + optional wet-track override.
    Returns full algorithm output with bet recommendations.
    """
    raw = await file.read()
    horses = parse_drf(raw)

    if not horses:
        raise HTTPException(status_code=422, detail="Could not parse any horses from the DRF file.")

    # Determine track from file or form param
    detected_track = horses[0].race   # placeholder; real track is in DRF col[0]
    # Re-parse just to get the track code
    import csv, io
    content = raw.decode("latin-1", errors="replace")
    first_row = next(csv.reader(io.StringIO(content)), [])
    file_track = first_row[0].strip().upper() if first_row else ""
    track = (track_code or file_track or "MTH").upper()

    file_date_str = first_row[1].strip() if len(first_row) > 1 else date.today().strftime("%Y%m%d")
    try:
        race_date = date.fromisoformat(file_date_str[:4] + "-" + file_date_str[4:6] + "-" + file_date_str[6:8])
    except Exception:
        race_date = date.today()

    track_info = get_track(track)

    # Fetch weather, scratches, live odds concurrently
    weather, scratches, live_condition = await asyncio.gather(
        fetch_weather(track_info["lat"], track_info["lon"]),
        fetch_scratches(track, race_date),
        fetch_track_condition(track),
        return_exceptions=True,
    )
    if isinstance(weather, Exception):      weather = None
    if isinstance(scratches, Exception):    scratches = []
    if isinstance(live_condition, Exception): live_condition = None

    # Determine wet track
    if manual_wet is not None:
        wet = manual_wet
    elif live_condition and live_condition.upper() in {"SLOPPY", "MUDDY"}:
        wet = True
    else:
        wet = weather_is_wet(weather) if isinstance(weather, WeatherData) else False

    track_condition = live_condition or (
        weather.track_condition_estimate if isinstance(weather, WeatherData) else "FAST"
    )

    # Group horses by race
    by_race: dict[int, list] = defaultdict(list)
    for h in horses:
        by_race[h.race].append(h)

    races: List[RaceResult] = []
    for race_num in sorted(by_race.keys()):
        field = by_race[race_num]
        ranked = rank_field(field, wet, scratches)

        if len(ranked) < 2:
            continue

        win   = ranked[0]
        alt   = ranked[1]
        show  = ranked[2] if len(ranked) > 2 else None
        gap   = win.total_score - alt.total_score
        conf  = "HIGH" if gap > 9 else "MEDIUM" if gap > 4 else "LOW"

        bets = build_bet_recommendations(ranked, wet, field[0].race_type)

        races.append(RaceResult(
            race_num=race_num,
            race_type=field[0].race_type,
            distance=field[0].distance,
            surface=field[0].surface,
            purse=field[0].purse,
            post_time=None,   # post times can be added from live data
            picks=ranked,
            win_pick=win,
            alt_pick=alt,
            show_pick=show,
            bet_recommendations=bets,
            confidence=conf,
            gap_1_2=round(gap, 2),
        ))

    from datetime import datetime
    return AnalysisResponse(
        track=track,
        date=race_date.isoformat(),
        weather=weather if isinstance(weather, WeatherData) else None,
        is_wet_track=wet,
        races=races,
        scratches=scratches,
        track_condition=track_condition,
        analysis_timestamp=datetime.now().isoformat(),
    )


@app.get("/api/weather")
async def get_weather(lat: float, lon: float):
    w = await fetch_weather(lat, lon)
    return w


@app.get("/api/scratches")
async def get_scratches(track: str, race_date: Optional[str] = None):
    d = date.fromisoformat(race_date) if race_date else date.today()
    return await fetch_scratches(track, d)


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "2.1.0"}
