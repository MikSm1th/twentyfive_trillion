import numpy as np

LEAGUE_BASELINE = {
    '1B': 0.145, '2B': 0.045, '3B': 0.005, 'HR': 0.035, 'BB': 0.080, 'OUT': 0.690
}

def build_transition_rules() -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """Precomputes next states and runs for 24 base-out states (8 base configs x 3 out tiers)."""
    events = ['1B', '2B', '3B', 'HR', 'BB', 'OUT']
    next_state = {ev: np.zeros(24, dtype=int) for ev in events}
    runs_scored = {ev: np.zeros(24, dtype=int) for ev in events}

    for outs in range(3):
        for base_code in range(8):
            s = (outs * 8) + base_code
            b1, b2, b3 = bool(base_code & 1), bool(base_code & 2), bool(base_code & 4)

            if outs + 1 == 3:
                next_state['OUT'][s] = -1  # Half-inning terminates
            else:
                next_state['OUT'][s] = ((outs + 1) * 8) + base_code
            runs_scored['OUT'][s] = 0

            # Walk (BB) force advances
            nb1, nb2, nb3 = 1, int(b2 or b1), int(b3 or (b1 and b2))
            next_state['BB'][s] = (outs * 8) + (nb1 | (nb2 << 1) | (nb3 << 2))
            runs_scored['BB'][s] = int(b1 and b2 and b3)

            # Hits
            next_state['1B'][s] = (outs * 8) + (1 | (int(b1) << 1) | (int(b2) << 2))
            runs_scored['1B'][s] = int(b3)

            next_state['2B'][s] = (outs * 8) + (2 | (int(b1) << 2))
            runs_scored['2B'][s] = int(b2) + int(b3)

            next_state['3B'][s] = (outs * 8) + 4
            runs_scored['3B'][s] = int(b1) + int(b2) + int(b3)

            next_state['HR'][s] = (outs * 8) + 0
            runs_scored['HR'][s] = int(b1) + int(b2) + int(b3) + 1

    return next_state, runs_scored

TRANS_NEXT, TRANS_RUNS = build_transition_rules()