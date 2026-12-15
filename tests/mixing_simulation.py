"""Simulation utilities for session-mixing analyses.

This module is intentionally not a pytest test module.
"""

from __future__ import annotations

__test__ = False

from dataclasses import dataclass
import random
from pathlib import Path

import pandas as pd

from core.algorithm import run_session_generation_with_seed_optimization
from core.data_loader import load_players_frame


@dataclass(frozen=True)
class SimulationConfig:
    """Configuration for repeated session simulations."""

    xlsx_path: Path
    num_sessions: int = 1000
    min_players: int = 10
    max_players: int = 18
    num_rounds: int = 4
    type_preferences: tuple[str, ...] = ("balanced", "balanced", "level", "level")
    gender_preferences: tuple[str, ...] = ("mixed", "open", "mixed", "open")
    first_seed: int = 0
    last_seed: int = 9
    num_iter: int = 435
    global_seed: int = 42
    spectrum: bool = True
    weight_same_teammate: int = 5
    never_met_bonus_per_player: int = 2
    never_met_bonus_cap: int = 4
    verbose: bool = True
    progress_every: int = 25


@dataclass
class SessionSimulationResult:
    """One simulated session result."""

    session_idx: int
    sampled_names: list[str]
    chosen_seed: int | None
    session: object | None


@dataclass
class SimulationBatchResult:
    """Batch simulation output container."""

    roster_df: pd.DataFrame
    results: list[SessionSimulationResult]
    num_sessions_requested: int
    num_sessions_completed: int
    num_sessions_failed: int


def load_roster(config: SimulationConfig) -> pd.DataFrame:
    """Load and validate roster DataFrame once."""
    df = load_players_frame(config.xlsx_path)
    if len(df.index) < config.min_players:
        raise ValueError(
            f"Roster has only {len(df.index)} players; "
            f"need at least {config.min_players}."
        )
    return df


def run_simulations(config: SimulationConfig) -> SimulationBatchResult:
    """Run repeated simulations with reproducible roster sampling."""
    rng = random.Random(config.global_seed)
    df = load_roster(config)
    all_names = list(df.index)

    if config.verbose:
        print(
            f"Starting simulation batch: {config.num_sessions} sessions "
            f"({config.min_players}-{config.max_players} players, {config.num_rounds} rounds)."
        )

    results: list[SessionSimulationResult] = []

    for session_idx in range(config.num_sessions):
        if (
            config.verbose
            and config.progress_every > 0
            and (session_idx + 1) % config.progress_every == 0
        ):
            print(f"  Progress: {session_idx + 1} / {config.num_sessions}")

        n_players = rng.randint(config.min_players, min(config.max_players, len(all_names)))
        sampled_names = rng.sample(all_names, n_players)
        sub_df = df.loc[sampled_names]

        session, chosen_seed = run_session_generation_with_seed_optimization(
            df=sub_df,
            amount_of_rounds=config.num_rounds,
            type_preferences=list(config.type_preferences),
            gender_preferences=list(config.gender_preferences),
            first_seed=config.first_seed,
            last_seed=config.last_seed,
            num_iter=config.num_iter,
            spectrum=config.spectrum,
            weight_same_teammate=config.weight_same_teammate,
            never_met_bonus_per_player=config.never_met_bonus_per_player,
            never_met_bonus_cap=config.never_met_bonus_cap,
            print_progress=False,
            print_all_happiness=False,
        )

        results.append(
            SessionSimulationResult(
                session_idx=session_idx,
                sampled_names=sampled_names,
                chosen_seed=chosen_seed,
                session=session,
            )
        )

    num_completed = sum(1 for r in results if r.session is not None)
    if config.verbose:
        print(
            f"Simulation batch finished: {num_completed} successful / "
            f"{config.num_sessions} requested."
        )

    return SimulationBatchResult(
        roster_df=df,
        results=results,
        num_sessions_requested=config.num_sessions,
        num_sessions_completed=num_completed,
        num_sessions_failed=config.num_sessions - num_completed,
    )
