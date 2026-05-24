from pydantic import BaseModel
from typing import Optional, List


class PastRace(BaseModel):
    date: str
    days_ago: int
    track: str
    finish: int
    condition: str
    distance: int
    surface: str
    race_class: str
    purse: int


class Horse(BaseModel):
    race: int
    post: int
    name: str
    ml_odds: float
    age: int
    sex: str
    weight: int
    trainer: str
    trainer_starts: int
    trainer_wins: int
    trainer_places: int
    trainer_shows: int
    trainer_win_pct: float
    jockey: str
    jockey_starts: int
    jockey_wins: int
    jockey_win_pct: float
    surface: str
    distance: int
    race_type: str
    purse: int
    drf_rating: float
    days_off: int
    sire: str
    dam: str
    past_races: List[PastRace]
    # Off-track profile
    wet_dirt_wins: int = 0
    wet_dirt_itm: int = 0
    wet_dirt_races: int = 0
    wet_turf_wins: int = 0
    wet_turf_itm: int = 0
    wet_turf_races: int = 0


class ScoredHorse(BaseModel):
    horse: Horse
    total_score: float
    score_breakdown: dict
    offtrack_flag: str  # ★ ◎ ✗ ?
    is_scratched: bool = False


class BetRecommendation(BaseModel):
    bet_type: str           # WIN, EXACTA_BOX, TRIFECTA_BOX, etc.
    horses: List[str]
    reasoning: str
    confidence: str         # HIGH, MEDIUM, LOW
    min_odds: Optional[float]
    recommended_pool: str   # FIXED or PARIMUTUEL
    unit_size: int          # 1, 2, or 3 units
    is_value: bool
    value_note: str = ""


class RaceResult(BaseModel):
    race_num: int
    race_type: str
    distance: int
    surface: str
    purse: int
    post_time: Optional[str]
    picks: List[ScoredHorse]      # full ranked field
    win_pick: ScoredHorse
    alt_pick: ScoredHorse
    show_pick: Optional[ScoredHorse]
    bet_recommendations: List[BetRecommendation]
    confidence: str
    gap_1_2: float


class WeatherData(BaseModel):
    temp_f: float
    description: str
    wind_mph: float
    wind_dir: str
    humidity: int
    is_raining: bool
    precip_mm: float
    track_condition_estimate: str   # FAST, GOOD, SLOPPY, MUDDY
    turf_condition_estimate: str    # FIRM, GOOD, SOFT, YIELDING


class TrackInfo(BaseModel):
    code: str
    name: str
    city: str
    state: str
    lat: float
    lon: float
    timezone: str


class AnalysisResponse(BaseModel):
    track: str
    date: str
    weather: Optional[WeatherData]
    is_wet_track: bool
    races: List[RaceResult]
    scratches: List[str]
    track_condition: str
    analysis_timestamp: str
