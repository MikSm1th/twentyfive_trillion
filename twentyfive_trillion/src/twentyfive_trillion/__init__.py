"""TwentyFive Trillion baseball simulation and projection package."""

from twentyfive_trillion.data.mlb_api import MLBStatsProcessor
from twentyfive_trillion.sabermetrics.log5 import log5_multi_event
from twentyfive_trillion.sabermetrics.markov_rules import build_transition_rules, LEAGUE_BASELINE
from twentyfive_trillion.simulation.quality_start import simulate_quality_start_markov
from twentyfive_trillion.simulation.scoring import calculate_fanduel_pitcher_points

__version__ = "0.1.0"

__all__ = [
    "MLBStatsProcessor",
    "log5_multi_event",
    "build_transition_rules",
    "LEAGUE_BASELINE",
    "simulate_quality_start_markov",
    "calculate_fanduel_pitcher_points",
]