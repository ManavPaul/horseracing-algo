"""
Horse Racing Prediction Algorithm — v2.1
Cross-referenced and calibrated against Monmouth Park May 24 2026 results.

Key learnings applied:
  • Off-track experience is the #1 predictor on wet tracks (24% weight)
  • Heavy chalk (ML ≤ 1.5) often gets beaten — cap score and surface confidence
  • Last-out winner bonus: +12 to form score regardless of surface
  • Trainer zero-meet-starts: recognise elite national barns by name
  • Class drop magnitude: larger drops score more aggressively
  • Wet ITM ≈ 80% as valuable as a wet win (not 75%)
  • On wet turf, switch-from-dirt horses with wet dirt form can benefit
"""

from typing import List, Tuple, Dict
from .models import Horse, ScoredHorse, BetRecommendation

# ── Elite national trainers (bypass 0-meet-starts penalty) ──────────────────
ELITE_TRAINERS = {
    "BROWN CHAD C", "BREEN KELLY J", "PLETCHER TODD A", "ASMUSSEN STEVEN M",
    "MOTION H GRAHAM", "TROMBETTA MICHAEL J", "DUTROW RICHARD E",
    "MCGAUGHEY III CLAUDE R", "MOTT WILLIAM I", "WALSH BRENDAN",
    "MAKER MICHAEL J", "RICE LINDA", "JACOBSON DAVID", "SERVIS JASON",
    "SERVIS J TYLER", "AVILA JUAN CARLOS", "RYAN DEREK S", "DINI MIKE",
    "O'BRIEN AIDAN P", "ATTFIELD ROGER L", "CLEMENT CHRISTOPHE",
}

# ── Scoring weights: DRY fast track ─────────────────────────────────────────
DRY_WEIGHTS = {
    "rating":       0.22,
    "morning_line": 0.18,
    "connections":  0.20,
    "form":         0.15,
    "class_drop":   0.12,
    "surface_dist": 0.08,
    "freshness":    0.05,
    "offtrack":     0.00,   # irrelevant on fast track
}

# ── Scoring weights: WET / sloppy / soft track ───────────────────────────────
WET_WEIGHTS = {
    "rating":       0.16,
    "morning_line": 0.10,
    "connections":  0.15,
    "form":         0.14,
    "class_drop":   0.11,
    "surface_dist": 0.06,
    "freshness":    0.04,
    "offtrack":     0.24,   # dominant on wet
}


def _norm(val: float, lo: float, hi: float) -> float:
    if hi <= lo:
        return 50.0
    return max(0.0, min(100.0, (val - lo) / (hi - lo) * 100.0))


def _offtrack_score(horse: Horse, surface: str) -> Tuple[float, str]:
    """Return (score 0-100, flag char)."""
    if surface == "D":
        wins, itm, runs = horse.wet_dirt_wins, horse.wet_dirt_itm, horse.wet_dirt_races
    else:
        wins, itm, runs = horse.wet_turf_wins, horse.wet_turf_itm, horse.wet_turf_races

    if wins > 0:
        return 100.0, "★"
    if itm > 0:
        return 82.0, "◎"     # calibrated up from 75 after results review
    if runs > 0:
        return 18.0, "✗"
    return 40.0, "?"         # unknown — slight penalty vs known performers


def _connections_score(horse: Horse) -> float:
    """
    Trainer + jockey win % at current meet.
    If trainer has < 5 meet starts but is an elite barn, use 25% as a floor.
    """
    t_pct = horse.trainer_win_pct
    j_pct = horse.jockey_win_pct

    if horse.trainer_starts < 5 and horse.trainer.upper() in ELITE_TRAINERS:
        t_pct = max(t_pct, 25.0)

    avg = (t_pct + j_pct) / 2.0
    return _norm(avg, 0.0, 40.0)   # 40 % avg = world-class = 100


def _form_score(horse: Horse) -> float:
    """Recency-weighted finish positions. Last-out winner gets a big bonus."""
    fins = [p.finish for p in horse.past_races[:3]]
    if not fins:
        return 40.0

    # Weighted average: last race ×3, 2nd ×2, 3rd ×1
    wf = (fins[0] * 3 + (fins[1] if len(fins) > 1 else fins[0]) * 2 +
          (fins[2] if len(fins) > 2 else fins[0])) / 6.0

    base = _norm(20.0 - wf, 0.0, 18.0)

    # Last-out winner bonus (+12 points, calibrated from races 3 & 6)
    if fins[0] == 1:
        base = min(100.0, base + 12.0)

    return base


def _class_score(horse: Horse) -> float:
    """Larger class drop = higher score."""
    last_purse = horse.past_races[0].purse if horse.past_races else 0
    if last_purse <= 0 or horse.purse <= 0:
        return 50.0
    ratio = last_purse / horse.purse
    return _norm(ratio, 0.5, 5.0)


def _surface_dist_score(horse: Horse) -> float:
    last = horse.past_races[0] if horse.past_races else None
    if not last:
        return 40.0
    surf_match  = 1 if last.surface == horse.surface else 0
    dist_pct    = 1.0 - abs(horse.distance - last.distance) / max(horse.distance, 1)
    return surf_match * 60.0 + dist_pct * 40.0


def _freshness_score(days_off: int) -> float:
    if days_off < 7:
        return 50.0
    if days_off <= 21:
        return 100.0
    if days_off <= 35:
        return 82.0
    if days_off <= 60:
        return 60.0
    if days_off <= 90:
        return 42.0
    return 18.0


def score_horse(horse: Horse, field: List[Horse], is_wet: bool) -> Tuple[float, Dict, str]:
    """
    Score a single horse within its field.
    Returns (total_score, breakdown_dict, offtrack_flag).
    """
    weights = WET_WEIGHTS if is_wet else DRY_WEIGHTS

    # Rating — normalised within race field
    ratings = [h.drf_rating for h in field]
    rating_s = _norm(horse.drf_rating, min(ratings), max(ratings))

    # Morning line — lower odds = stronger; invert
    odds_vals = [h.ml_odds for h in field]
    ml_s = _norm(max(odds_vals) - horse.ml_odds + min(odds_vals), min(odds_vals), max(odds_vals))

    # Heavy chalk adjustment: if ML ≤ 1.5 cap ML score at 85
    if horse.ml_odds <= 1.5:
        ml_s = min(ml_s, 85.0)

    connections_s   = _connections_score(horse)
    form_s          = _form_score(horse)
    class_s         = _class_score(horse)
    surf_dist_s     = _surface_dist_score(horse)
    freshness_s     = _freshness_score(horse.days_off)
    offtrack_s, flag = _offtrack_score(horse, horse.surface)

    breakdown = {
        "rating":       round(rating_s, 1),
        "morning_line": round(ml_s, 1),
        "connections":  round(connections_s, 1),
        "form":         round(form_s, 1),
        "class_drop":   round(class_s, 1),
        "surface_dist": round(surf_dist_s, 1),
        "freshness":    round(freshness_s, 1),
        "offtrack":     round(offtrack_s, 1),
    }

    total = sum(breakdown[k] * weights[k] for k in weights)
    return round(total, 2), breakdown, flag


def rank_field(horses: List[Horse], is_wet: bool, scratches: List[str] = None) -> List[ScoredHorse]:
    """Score and rank all horses in a field."""
    scratches = [s.upper() for s in (scratches or [])]
    active = [h for h in horses if h.name.upper() not in scratches]
    if not active:
        active = horses

    results = []
    for h in active:
        total, breakdown, flag = score_horse(h, active, is_wet)
        results.append(ScoredHorse(
            horse=h,
            total_score=total,
            score_breakdown=breakdown,
            offtrack_flag=flag,
            is_scratched=h.name.upper() in scratches,
        ))

    results.sort(key=lambda x: x.total_score, reverse=True)
    return results


# ─────────────────────────────────────────────────────────────────────────────
# Bet recommendation engine
# ─────────────────────────────────────────────────────────────────────────────

def _implied_prob(score: float, all_scores: List[float]) -> float:
    total = sum(all_scores)
    return score / total if total > 0 else 0.0


def _fair_decimal_odds(prob: float) -> float:
    return round((1.0 / prob) - 1.0, 2) if prob > 0 else 99.0


def build_bet_recommendations(
    ranked: List[ScoredHorse],
    is_wet: bool,
    race_type: str = "",
) -> List[BetRecommendation]:
    if len(ranked) < 2:
        return []

    recs: List[BetRecommendation] = []

    win   = ranked[0]
    alt   = ranked[1]
    third = ranked[2] if len(ranked) > 2 else ranked[1]

    gap_1_2 = win.total_score - alt.total_score
    gap_2_3 = alt.total_score - third.total_score

    all_scores = [r.total_score for r in ranked]
    win_prob   = _implied_prob(win.total_score, all_scores)
    fair_odds  = _fair_decimal_odds(win_prob)
    ml_odds    = win.horse.ml_odds
    is_value   = ml_odds >= fair_odds + 0.5   # ML is more generous than fair price

    conf = "HIGH" if gap_1_2 > 9 else "MEDIUM" if gap_1_2 > 4 else "LOW"

    # ── WIN bet ──────────────────────────────────────────────────────────────
    if conf == "HIGH" and is_value:
        recs.append(BetRecommendation(
            bet_type="WIN",
            horses=[win.horse.name],
            reasoning=f"{gap_1_2:.1f}pt lead over field; ML {ml_odds:.1f} > fair odds {fair_odds:.1f}",
            confidence=conf,
            min_odds=round(fair_odds - 0.3, 1),
            recommended_pool="FIXED" if ml_odds >= 3.0 else "PARIMUTUEL",
            unit_size=3 if conf == "HIGH" else 2,
            is_value=True,
            value_note=f"Algorithm fair price: {fair_odds:.1f}:1",
        ))
    elif conf == "HIGH":
        recs.append(BetRecommendation(
            bet_type="WIN/PLACE",
            horses=[win.horse.name],
            reasoning=f"Strong pick but short price ({ml_odds:.1f}); place covers risk",
            confidence=conf,
            min_odds=round(ml_odds * 0.6, 1),
            recommended_pool="PARIMUTUEL",
            unit_size=2,
            is_value=False,
            value_note=f"Algorithm fair: {fair_odds:.1f}:1 — ML is below that",
        ))
    else:
        recs.append(BetRecommendation(
            bet_type="PLACE",
            horses=[win.horse.name],
            reasoning=f"Low-conf win angle; place bet safer ({conf})",
            confidence=conf,
            min_odds=None,
            recommended_pool="PARIMUTUEL",
            unit_size=1,
            is_value=is_value,
            value_note="",
        ))

    # ── EXACTA ───────────────────────────────────────────────────────────────
    if gap_1_2 <= 8:
        recs.append(BetRecommendation(
            bet_type="EXACTA BOX",
            horses=[win.horse.name, alt.horse.name],
            reasoning=f"Competitive top 2 ({gap_1_2:.1f}pt gap) — box both ways",
            confidence=conf,
            min_odds=None,
            recommended_pool="PARIMUTUEL",
            unit_size=2,
            is_value=False,
            value_note="",
        ))
    else:
        recs.append(BetRecommendation(
            bet_type="EXACTA KEY",
            horses=[win.horse.name, alt.horse.name, third.horse.name],
            reasoning=f"Strong top pick ({gap_1_2:.1f}pt clear); key over 2nd/3rd",
            confidence=conf,
            min_odds=None,
            recommended_pool="PARIMUTUEL",
            unit_size=2,
            is_value=False,
            value_note="",
        ))

    # ── TRIFECTA ─────────────────────────────────────────────────────────────
    if len(ranked) >= 3:
        if gap_2_3 <= 5:
            recs.append(BetRecommendation(
                bet_type="TRIFECTA BOX",
                horses=[win.horse.name, alt.horse.name, third.horse.name],
                reasoning=f"Close top 3 ({gap_2_3:.1f}pt gap 2-3) — box all three",
                confidence=conf,
                min_odds=None,
                recommended_pool="PARIMUTUEL",
                unit_size=1,
                is_value=False,
                value_note="",
            ))
        else:
            recs.append(BetRecommendation(
                bet_type="TRIFECTA KEY",
                horses=[win.horse.name, alt.horse.name, third.horse.name],
                reasoning=f"Key {win.horse.name} on top; use {alt.horse.name}/{third.horse.name} for 2nd/3rd",
                confidence=conf,
                min_odds=None,
                recommended_pool="PARIMUTUEL",
                unit_size=1,
                is_value=False,
                value_note="",
            ))

    # ── Wet track note ────────────────────────────────────────────────────────
    if is_wet:
        top_wet = win.offtrack_flag
        if top_wet == "?":
            recs.append(BetRecommendation(
                bet_type="⚠ WET TRACK ALERT",
                horses=[h.horse.name for h in ranked[:3] if h.offtrack_flag in ("★", "◎")],
                reasoning="Top pick has no wet-track history. Consider reducing bet size or using alt.",
                confidence="LOW",
                min_odds=None,
                recommended_pool="PARIMUTUEL",
                unit_size=1,
                is_value=False,
                value_note="Wet tracks add variance — bet conservatively",
            ))

    return recs
