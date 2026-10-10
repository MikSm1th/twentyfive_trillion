import numpy as np
from twentyfive_trillion.sabermetrics.log5 import log5_multi_event
from twentyfive_trillion.sabermetrics.markov_rules import TRANS_NEXT, TRANS_RUNS

def simulate_quality_start_markov(
    lineup_profiles: list[dict],
    pitcher_profile: dict,
    league_baseline: dict,
    k_per_9: float = 9.0
) -> tuple[int, dict[str, int]]:
    """Simulates 6 innings (18 outs) tracking discrete base-out Markov states."""
    total_outs = 0
    total_runs = 0
    batter_index = 0
    current_state = 0
    events_logged = {'1B': 0, '2B': 0, '3B': 0, 'HR': 0, 'BB': 0, 'K': 0, 'OUT': 0}
    event_names = ['1B', '2B', '3B', 'HR', 'BB', 'OUT']

    # Probability an out is a strikeout
    p_k_on_out = min(1.0, (k_per_9 / 9.0) / 3.0)

    while total_outs < 18:
        batter = lineup_profiles[batter_index % len(lineup_profiles)]
        matchup = log5_multi_event(batter, pitcher_profile, league_baseline)
        probs = [matchup[e] for e in event_names]

        result = np.random.choice(event_names, p=probs)
        events_logged[result] += 1

        if result == 'OUT':
            total_outs += 1
            if np.random.rand() < p_k_on_out:
                events_logged['K'] += 1

        total_runs += TRANS_RUNS[result][current_state]
        dest_state = TRANS_NEXT[result][current_state]
        current_state = 0 if dest_state == -1 else dest_state
        batter_index += 1

    return total_runs, events_logged