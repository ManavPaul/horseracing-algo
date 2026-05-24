"""
DRF (Daily Racing Form) file parser.

Column layout (0-indexed, from reverse-engineering):
  [0]   track code
  [1]   date YYYYMMDD
  [2]   race number
  [5]   distance in yards
  [6]   surface  D/T
  [10]  race type / condition label
  [11]  purse
  [16]  runners list  (semicolon-separated)
  [23]  days since last race (from DRF export date)
  [27]  trainer name
  [28-31] trainer starts/wins/places/shows at current meet
  [32]  jockey name
  [34-37] jockey starts/wins/places/shows at current meet
  [38]  owner
  [42]  post position / program number
  [43]  morning line odds
  [44]  horse name
  [46]  age
  [48]  sex
  [50]  weight
  [51]  sire
  [53]  dam
  [250] DRF composite rating
  Past race n (n=0..11, consecutive column offsets):
    [255+n] date
    [265+n] days gap to prior race
    [275+n] track code
    [295+n] finish position
    [305+n] track condition
    [315+n] distance yards
    [325+n] surface
    [345+n] early running position
    [355+n] late running position
    [535+n] race class abbreviation
    [555+n] purse
"""

import csv
import io
from datetime import datetime, date
from typing import List, Optional

from .models import Horse, PastRace


WET_DIRT_CONDS = {"SY", "MY", "GD", "WF", "MU", "SL", "SLO", "MUD"}
WET_TURF_CONDS = {"YL", "SF", "HY", "GY", "SO", "YLD", "SFT", "GD"}


def _safe_float(s, default=0.0):
    try:
        return float(str(s).strip())
    except Exception:
        return default


def _safe_int(s, default=0):
    try:
        return int(str(s).strip())
    except Exception:
        return default


def _win_pct(starts: str, wins: str) -> float:
    s, w = _safe_int(starts), _safe_int(wins)
    return round(w / s * 100, 1) if s > 0 else 0.0


def _days_since(datestr: str, today: Optional[date] = None) -> int:
    try:
        d = datetime.strptime(str(datestr).strip(), "%Y%m%d").date()
        ref = today or date.today()
        return (ref - d).days
    except Exception:
        return 999


def parse_drf(file_bytes: bytes) -> List[Horse]:
    """Parse a DRF file and return a list of Horse objects."""
    content = file_bytes.decode("latin-1", errors="replace")
    reader = csv.reader(io.StringIO(content))
    raw_rows = list(reader)

    # Determine date from first valid row
    export_date: Optional[date] = None
    for row in raw_rows:
        if len(row) > 2 and len(str(row[1]).strip()) == 8 and str(row[1]).strip().isdigit():
            try:
                export_date = datetime.strptime(row[1].strip(), "%Y%m%d").date()
                break
            except Exception:
                pass

    horses: List[Horse] = []
    for row in raw_rows:
        if len(row) < 300:
            continue

        # Basic validation
        try:
            race_num = int(row[2].strip())
        except Exception:
            continue

        horse_name = row[44].strip()
        if not horse_name:
            continue

        # Past races  (up to 12, stored consecutively)
        past_races: List[PastRace] = []
        for n in range(12):
            date_s = row[255 + n].strip() if len(row) > 255 + n else ""
            if not date_s or not date_s.isdigit() or len(date_s) != 8:
                break
            fin_s   = row[295 + n].strip() if len(row) > 295 + n else ""
            cond_s  = row[305 + n].strip() if len(row) > 305 + n else ""
            dist_s  = row[315 + n].strip() if len(row) > 315 + n else ""
            surf_s  = row[325 + n].strip() if len(row) > 325 + n else ""
            trk_s   = row[275 + n].strip() if len(row) > 275 + n else ""
            cls_s   = row[535 + n].strip() if len(row) > 535 + n else ""
            purse_s = row[555 + n].strip() if len(row) > 555 + n else ""
            past_races.append(PastRace(
                date=date_s,
                days_ago=_days_since(date_s, export_date),
                track=trk_s,
                finish=_safe_int(fin_s, 99),
                condition=cond_s.upper(),
                distance=_safe_int(dist_s),
                surface=surf_s.upper(),
                race_class=cls_s,
                purse=_safe_int(purse_s),
            ))

        # Off-track profiling
        wet_dirt_wins = wet_dirt_itm = wet_dirt_races = 0
        wet_turf_wins = wet_turf_itm = wet_turf_races = 0
        for p in past_races:
            s_up = p.surface.upper()
            c_up = p.condition.upper()
            if s_up == "D" and c_up in WET_DIRT_CONDS:
                wet_dirt_races += 1
                if p.finish == 1:
                    wet_dirt_wins += 1
                if p.finish <= 3:
                    wet_dirt_itm += 1
            if s_up == "T" and c_up in WET_TURF_CONDS:
                wet_turf_races += 1
                if p.finish == 1:
                    wet_turf_wins += 1
                if p.finish <= 3:
                    wet_turf_itm += 1

        horses.append(Horse(
            race=race_num,
            post=_safe_int(row[42]),
            name=horse_name,
            ml_odds=_safe_float(row[43]),
            age=_safe_int(row[46]),
            sex=row[48].strip(),
            weight=_safe_int(row[50]),
            trainer=row[27].strip(),
            trainer_starts=_safe_int(row[28]),
            trainer_wins=_safe_int(row[29]),
            trainer_places=_safe_int(row[30]),
            trainer_shows=_safe_int(row[31]),
            trainer_win_pct=_win_pct(row[28], row[29]),
            jockey=row[32].strip(),
            jockey_starts=_safe_int(row[34]),
            jockey_wins=_safe_int(row[35]),
            jockey_win_pct=_win_pct(row[34], row[35]),
            surface=row[6].strip().upper(),
            distance=_safe_int(row[5]),
            race_type=row[10].strip(),
            purse=_safe_int(row[11]),
            drf_rating=_safe_float(row[250]),
            days_off=past_races[0].days_ago if past_races else 999,
            sire=row[51].strip() if len(row) > 51 else "",
            dam=row[53].strip() if len(row) > 53 else "",
            past_races=past_races,
            wet_dirt_wins=wet_dirt_wins,
            wet_dirt_itm=wet_dirt_itm,
            wet_dirt_races=wet_dirt_races,
            wet_turf_wins=wet_turf_wins,
            wet_turf_itm=wet_turf_itm,
            wet_turf_races=wet_turf_races,
        ))

    return horses
