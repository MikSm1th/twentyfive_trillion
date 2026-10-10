from twentyfive_trillion.sabermetrics.markov_rules import LEAGUE_BASELINE
from twentyfive_trillion.simulation.quality_start import simulate_quality_start_markov

def test_single_game_simulation_runs():
    dummy_batter = {'1B': 0.15, '2B': 0.05, '3B': 0.005, 'HR': 0.03, 'BB': 0.08, 'OUT': 0.685}
    dummy_pitcher = {'1B': 0.14, '2B': 0.04, '3B': 0.005, 'HR': 0.03, 'BB': 0.07, 'OUT': 0.715}
    lineup = [dummy_batter] * 9

    runs, events = simulate_quality_start_markov(lineup, dummy_pitcher, LEAGUE_BASELINE, k_per_9=9.0)
    assert runs >= 0
    assert events['OUT'] == 18