"""
Live race data service.
Fetches scratches, live odds, and race post times from Equibase public pages.
Degrades gracefully — all functions return empty / None rather than raising.
"""

import re
import httpx
from typing import List, Optional, Dict
from bs4 import BeautifulSoup
from datetime import date


EQUIBASE_CHANGES_URL = "https://www.equibase.com/static/latechanges/html/latechanges{track}-USA.html"
EQUIBASE_ENTRY_URL   = "https://www.equibase.com/static/entry/RaceCardIndex{track}{date}USA-EQB.html"


async def fetch_scratches(track: str, race_date: Optional[date] = None) -> List[str]:
    """Return list of scratched horse names for today's card."""
    url = EQUIBASE_CHANGES_URL.format(track=track.upper())
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True,
                                     headers={"User-Agent": "Mozilla/5.0"}) as client:
            resp = await client.get(url)
            if resp.status_code != 200:
                return []
            soup = BeautifulSoup(resp.text, "lxml")
            text = soup.get_text(" ", strip=True)

        scratches: List[str] = []
        # Equibase scratch lines look like: "Race 3 – Scratch – HORSE NAME"
        for match in re.finditer(
            r"scratch[^–\n]{0,40}[-–]\s*([A-Z][A-Z \'\.]{2,30})",
            text, re.IGNORECASE
        ):
            scratches.append(match.group(1).strip().upper())

        # Also find explicit "Scratched: NAME" patterns
        for match in re.finditer(r"scratched?:?\s+([A-Z][A-Z \'\.\-]{2,30})", text, re.IGNORECASE):
            name = match.group(1).strip().upper()
            if name not in scratches:
                scratches.append(name)

        return scratches
    except Exception:
        return []


async def fetch_live_odds(track: str, race_date: Optional[date] = None) -> Dict[str, Dict]:
    """
    Attempt to fetch morning-line / live odds from Equibase.
    Returns {horse_name: {ml: float, current: float}} — or empty dict on failure.
    """
    if race_date is None:
        race_date = date.today()
    date_str = race_date.strftime("%m%d%y")
    url = EQUIBASE_ENTRY_URL.format(track=track.upper(), date=date_str)

    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True,
                                     headers={"User-Agent": "Mozilla/5.0"}) as client:
            resp = await client.get(url)
            if resp.status_code != 200:
                return {}
            soup = BeautifulSoup(resp.text, "lxml")

        odds: Dict[str, Dict] = {}
        for row in soup.select("tr.horse-row, tr[data-horsename]"):
            name_el  = row.select_one(".horse-name, td.name")
            ml_el    = row.select_one(".ml-odds, td.ml")
            live_el  = row.select_one(".current-odds, td.current")
            if name_el:
                name = name_el.get_text(strip=True).upper()
                odds[name] = {
                    "ml":      _parse_odds(ml_el.get_text(strip=True) if ml_el else ""),
                    "current": _parse_odds(live_el.get_text(strip=True) if live_el else ""),
                }
        return odds
    except Exception:
        return {}


async def fetch_track_condition(track: str) -> Optional[str]:
    """Scrape Equibase late changes for the posted track condition."""
    url = EQUIBASE_CHANGES_URL.format(track=track.upper())
    try:
        async with httpx.AsyncClient(timeout=8.0, follow_redirects=True,
                                     headers={"User-Agent": "Mozilla/5.0"}) as client:
            resp = await client.get(url)
            if resp.status_code != 200:
                return None
            text = BeautifulSoup(resp.text, "lxml").get_text(" ", strip=True)

        # Look for "Track Condition: FAST" or "Dirt: Sloppy" etc.
        for pat in [
            r"track condition[:\s]+([A-Za-z ]+?)(?:\s|$|\|)",
            r"dirt[:\s]+([A-Za-z]+)",
            r"condition[:\s]+([A-Za-z]+)",
        ]:
            m = re.search(pat, text, re.IGNORECASE)
            if m:
                cond = m.group(1).strip().upper()
                if cond in {"FAST", "GOOD", "SLOPPY", "MUDDY", "FIRM", "SOFT", "YIELDING", "HEAVY"}:
                    return cond
        return None
    except Exception:
        return None


def _parse_odds(s: str) -> Optional[float]:
    """Parse '5/2' or '5.0' or '5-2' into a float (decimal US odds)."""
    s = s.strip().replace("–", "-")
    try:
        if "/" in s:
            n, d = s.split("/", 1)
            return round(float(n) / float(d), 2)
        if "-" in s and not s.startswith("-"):
            n, d = s.split("-", 1)
            return round(float(n) / float(d), 2)
        return round(float(s), 2)
    except Exception:
        return None
