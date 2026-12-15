"""Metric extraction utilities for session-mixing analyses."""

from __future__ import annotations

__test__ = False

from collections import defaultdict
from typing import Any

import numpy as np
import pandas as pd


def _build_player_exposure_sets(session: Any) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
    """Return distinct co-participant and opponent sets per player name."""
    co_map: dict[str, set[str]] = defaultdict(set)
    opp_map: dict[str, set[str]] = defaultdict(set)

    for rnd in session.rounds:
        for game in rnd.games:
            team_a = list(game.team_A.players)
            team_b = list(game.team_B.players)
            all_players = team_a + team_b

            for player in all_players:
                others = {p.name for p in all_players if p.name != player.name}
                co_map[player.name].update(others)

            for player in team_a:
                opp_map[player.name].update({p.name for p in team_b})
            for player in team_b:
                opp_map[player.name].update({p.name for p in team_a})

    return co_map, opp_map


def _build_play_bench_counts(session: Any) -> tuple[dict[str, int], dict[str, int]]:
    """Return per-player counts of rounds played and benched."""
    played: dict[str, int] = defaultdict(int)
    benched: dict[str, int] = defaultdict(int)

    for rnd in session.rounds:
        for player in rnd.people_playing:
            played[player.name] += 1
        for player in rnd.not_playing:
            benched[player.name] += 1

    return played, benched


def compute_per_player_per_session_rows(
    session: Any,
    sampled_names: list[str],
    session_idx: int,
    chosen_seed: int | None,
) -> list[dict[str, Any]]:
    """Compute per-player metrics for one generated session."""
    n_players = len(sampled_names)
    co_map, opp_map = _build_player_exposure_sets(session)
    played, benched = _build_play_bench_counts(session)

    rows: list[dict[str, Any]] = []
    for name in sampled_names:
        games_played = int(played.get(name, 0))
        times_benched = int(benched.get(name, 0))
        rounds_present = games_played + times_benched

        unique_coparticipants = len(co_map.get(name, set()))
        unique_opponents = len(opp_map.get(name, set()))

        co_den = min(n_players - 1, 3 * games_played) if n_players > 1 else 0
        opp_den = min(n_players - 1, 2 * games_played) if n_players > 1 else 0

        co_coverage = (unique_coparticipants / co_den) if co_den > 0 else np.nan
        opp_coverage = (unique_opponents / opp_den) if opp_den > 0 else np.nan
        play_rate = (games_played / rounds_present) if rounds_present > 0 else np.nan

        if np.isnan(play_rate):
            composite = np.nan
        elif games_played == 0:
            composite = 0.0
        else:
            co_cov_fallback = 0.0 if np.isnan(co_coverage) else float(co_coverage)
            opp_cov_fallback = 0.0 if np.isnan(opp_coverage) else float(opp_coverage)
            composite = float(play_rate) * (0.5 * co_cov_fallback + 0.5 * opp_cov_fallback)

        rows.append(
            {
                "session_idx": session_idx,
                "chosen_seed": chosen_seed,
                "sampled_n_players": n_players,
                "Name": name,
                "games_played": games_played,
                "times_benched": times_benched,
                "rounds_present": rounds_present,
                "play_rate": play_rate,
                "unique_coparticipants": unique_coparticipants,
                "unique_opponents": unique_opponents,
                "co_coverage": co_coverage,
                "opp_coverage": opp_coverage,
                "composite_indicator": composite,
            }
        )

    return rows


def build_session_metrics_df(per_player_session_df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate per-player rows into one row per session."""
    if per_player_session_df.empty:
        return pd.DataFrame()

    return (
        per_player_session_df.groupby("session_idx", dropna=False)
        .agg(
            chosen_seed=("chosen_seed", "first"),
            sampled_n_players=("sampled_n_players", "first"),
            mean_play_rate=("play_rate", "mean"),
            mean_co_coverage=("co_coverage", "mean"),
            mean_opp_coverage=("opp_coverage", "mean"),
            mean_composite_indicator=("composite_indicator", "mean"),
            total_benches=("times_benched", "sum"),
            total_games=("games_played", "sum"),
        )
        .reset_index()
    )


def build_per_player_aggregated_df(
    per_player_session_df: pd.DataFrame,
    roster_df: pd.DataFrame,
) -> pd.DataFrame:
    """Aggregate metrics by player across all simulated sessions."""
    if per_player_session_df.empty:
        out = roster_df[["Name", "Gender", "Level"]].copy()
        out["sessions_participated"] = 0
        return out

    grouped = (
        per_player_session_df.groupby("Name", dropna=False)
        .agg(
            sessions_participated=("session_idx", "nunique"),
            games_played=("games_played", "sum"),
            times_benched=("times_benched", "sum"),
            rounds_present=("rounds_present", "sum"),
            mean_unique_coparticipants_per_session=("unique_coparticipants", "mean"),
            mean_unique_opponents_per_session=("unique_opponents", "mean"),
            mean_play_rate=("play_rate", "mean"),
            mean_co_coverage=("co_coverage", "mean"),
            mean_opp_coverage=("opp_coverage", "mean"),
            composite_indicator_mean=("composite_indicator", "mean"),
            composite_indicator_std=("composite_indicator", "std"),
            composite_indicator_p10=("composite_indicator", lambda s: s.quantile(0.10)),
            composite_indicator_p50=("composite_indicator", lambda s: s.quantile(0.50)),
            composite_indicator_p90=("composite_indicator", lambda s: s.quantile(0.90)),
        )
        .reset_index()
    )
    grouped["bench_rate"] = grouped["times_benched"] / grouped["rounds_present"].replace(0, np.nan)

    roster_meta = roster_df[["Name", "Gender", "Level"]].reset_index(drop=True)
    result = roster_meta.merge(grouped, on="Name", how="left")

    fill_int_cols = ["sessions_participated", "games_played", "times_benched", "rounds_present"]
    for col in fill_int_cols:
        result[col] = result[col].fillna(0).astype(int)

    return result.sort_values(["composite_indicator_mean", "mean_co_coverage"], ascending=[True, True])


def build_gender_summary_df(per_player_agg_df: pd.DataFrame) -> pd.DataFrame:
    """Compute gender-level aggregate summary."""
    valid = per_player_agg_df[per_player_agg_df["sessions_participated"] > 0]
    if valid.empty:
        return pd.DataFrame()

    return (
        valid.groupby("Gender", dropna=False)
        .agg(
            player_count=("Name", "count"),
            mean_sessions_participated=("sessions_participated", "mean"),
            mean_games_played=("games_played", "mean"),
            mean_times_benched=("times_benched", "mean"),
            mean_bench_rate=("bench_rate", "mean"),
            mean_co_coverage=("mean_co_coverage", "mean"),
            mean_opp_coverage=("mean_opp_coverage", "mean"),
            mean_play_rate=("mean_play_rate", "mean"),
            mean_composite_indicator=("composite_indicator_mean", "mean"),
            median_composite_indicator=("composite_indicator_mean", "median"),
            p10_composite_indicator=("composite_indicator_mean", lambda s: s.quantile(0.10)),
            p90_composite_indicator=("composite_indicator_mean", lambda s: s.quantile(0.90)),
        )
        .reset_index()
    )


def build_session_size_summary_df(session_metrics_df: pd.DataFrame) -> pd.DataFrame:
    """Summarize session-level quality by sampled session size."""
    if session_metrics_df.empty:
        return pd.DataFrame()

    return (
        session_metrics_df.groupby("sampled_n_players", dropna=False)
        .agg(
            session_count=("session_idx", "count"),
            mean_co_coverage=("mean_co_coverage", "mean"),
            mean_opp_coverage=("mean_opp_coverage", "mean"),
            mean_composite_indicator=("mean_composite_indicator", "mean"),
            p05_composite_indicator=("mean_composite_indicator", lambda s: s.quantile(0.05)),
            p50_composite_indicator=("mean_composite_indicator", lambda s: s.quantile(0.50)),
            p95_composite_indicator=("mean_composite_indicator", lambda s: s.quantile(0.95)),
        )
        .reset_index()
        .sort_values("sampled_n_players")
    )
