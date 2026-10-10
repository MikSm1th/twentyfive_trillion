import statsapi[cite: 1]

class MLBStatsProcessor:
    """Retrieves MLB statistics and generates Markov probability profiles."""

    @staticmethod
    def get_player_id(player_name: str) -> list[dict]:[cite: 1]
        results = statsapi.lookup_player(player_name)[cite: 1]
        if not results:
            raise ValueError(f"Player {player_name} not found.")[cite: 1]
        return [p for p in results if p.get("fullName") == player_name][cite: 1]

    @staticmethod
    def get_team_player_ids(roster_list: list[str]) -> dict[str, int]:[cite: 1]
        player_ids = {}
        for player_name in roster_list:[cite: 1]
            try:
                info = MLBStatsProcessor.get_player_id(player_name)[cite: 1]
                if info:
                    player_ids[player_name] = info[0]["id"][cite: 1]
            except ValueError:
                continue
        return player_ids[cite: 1]

    @staticmethod
    def get_player_stats(player_id: int, season_yr: int = 2026, stat_type: str = "hitting") -> dict:[cite: 1]
        stat_data = statsapi.player_stat_data(player_id, type="season", season=season_yr)[cite: 1]
        player_name = f"{stat_data.get('first_name', '')} {stat_data.get('last_name', '')}".strip()[cite: 1]

        if stat_type == "hitting":[cite: 1]
            stats = next((s["stats"] for s in stat_data.get("stats", []) if s["group"] == "hitting"), {})[cite: 1]
            hits = stats.get("hits", 0)[cite: 1]
            return {
                "Name": player_name,
                "AVG": float(stats.get("avg", 0.0)),
                "OBP": float(stats.get("obp", 0.0)),
                "SLG": float(stats.get("slg", 0.0)),
                "double_share": round(float(stats.get("doubles", 0.0) / hits), 3) if hits > 0 else 0.0,
                "triple_share": round(float(stats.get("triples", 0.0) / hits), 3) if hits > 0 else 0.0,
            }[cite: 1]
        elif stat_type == "pitching":[cite: 1]
            stats = next((s["stats"] for s in stat_data.get("stats", []) if s["group"] == "pitching"), {})[cite: 1]
            return {
                "Name": player_name,
                "WHIP": float(stats.get("whip", 0.0)),
                "BB_9": float(stats.get("walksPer9Inn", 0.0)),
                "HR_9": float(stats.get("homeRunsPer9", 0.0)),
                "K_9": float(stats.get("strikeoutsPer9Inn", 0.0)),
                "ERA": float(stats.get("era", 0.0)),
            }[cite: 1]
        raise ValueError(f"Unsupported stat_type: {stat_type}")[cite: 1]

    @staticmethod
    def slash_line_to_profile(avg: float, obp: float, slg: float, double_share: float = 0.20, triple_share: float = 0.02) -> dict:[cite: 1]
        p_out = 1.0 - obp[cite: 1]
        p_bb = obp - avg[cite: 1]
        p_h = avg * (1.0 - p_bb)[cite: 1]

        iso = slg - avg[cite: 1]
        iso_per_hit = iso / avg if avg > 0 else 0[cite: 1]
        hr_share = max(0.0, (iso_per_hit - double_share - 2 * triple_share) / 3.0)[cite: 1]
        single_share = max(0.0, 1.0 - double_share - triple_share - hr_share)[cite: 1]

        total_share = single_share + double_share + triple_share + hr_share[cite: 1]
        profile = {
            '1B': round(p_h * (single_share / total_share), 4),
            '2B': round(p_h * (double_share / total_share), 4),
            '3B': round(p_h * (triple_share / total_share), 4),
            'HR': round(p_h * (hr_share / total_share), 4),
            'BB': round(p_bb, 4),
            'OUT': round(p_out, 4),
        }[cite: 1]
        profile['OUT'] = round(profile['OUT'] + (1.0 - sum(profile.values())), 4)[cite: 1]
        return profile[cite: 1]

    @staticmethod
    def pitcher_stats_to_profile(whip: float, bb_9: float, hr_9: float, double_share: float = 0.19, triple_share: float = 0.02) -> dict:[cite: 1]
        tbf_per_ip = 3.0 + whip[cite: 1]
        p_out = 3.0 / tbf_per_ip[cite: 1]
        p_onbase = whip / tbf_per_ip[cite: 1]
        p_bb = min((bb_9 / 9.0) / tbf_per_ip, p_onbase * 0.45)[cite: 1]
        p_hr = (hr_9 / 9.0) / tbf_per_ip[cite: 1]

        p_hit_total = max(0.0, p_onbase - p_bb)[cite: 1]
        p_2b = p_hit_total * double_share[cite: 1]
        p_3b = p_hit_total * triple_share[cite: 1]
        p_1b = max(0.0, p_hit_total - p_hr - p_2b - p_3b)[cite: 1]

        profile = {
            '1B': round(p_1b, 4), '2B': round(p_2b, 4), '3B': round(p_3b, 4),
            'HR': round(p_hr, 4), 'BB': round(p_bb, 4), 'OUT': round(p_out, 4),
        }[cite: 1]
        profile['OUT'] = round(profile['OUT'] + (1.0 - sum(profile.values())), 4)[cite: 1]
        return profile[cite: 1]

    @classmethod
    def get_team_slash_profiles(cls, player_ids: dict[str, int], season_yr: int = 2026) -> dict[str, dict]:[cite: 1]
        profiles = {}
        for player, pid in player_ids.items():[cite: 1]
            try:
                stats = cls.get_player_stats(pid, season_yr=season_yr, stat_type='hitting')[cite: 1]
                profiles[player] = cls.slash_line_to_profile(
                    stats["AVG"], stats["OBP"], stats["SLG"], stats["double_share"], stats["triple_share"]
                )[cite: 1]
            except Exception:
                continue
        return profiles[cite: 1]