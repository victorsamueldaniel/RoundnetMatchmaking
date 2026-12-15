"""Analyze participant mixing efficiency over simulated sessions.

Usage examples:
    python tests/analyze_mixing_efficiency.py
    # prompt asks for roster xlsx path (or uses ROUNDNET_PLAYERS_XLSX)
    python tests/analyze_mixing_efficiency.py --num-sessions 1000
    python tests/analyze_mixing_efficiency.py --num-sessions 50 --output xlsx/mixing_efficiency_out.xlsx
    python tests/analyze_mixing_efficiency.py --xlsx-path xlsx/players.xlsx
"""

from __future__ import annotations

__test__ = False

import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tests.mixing_metrics import (
    build_gender_summary_df,
    build_per_player_aggregated_df,
    build_session_metrics_df,
    build_session_size_summary_df,
    compute_per_player_per_session_rows,
)
from tests.mixing_simulation import SimulationConfig, run_simulations


DEFAULT_XLSX_PATH = ROOT / "xlsx" / "inscription_niveau_spectre.xlsx"
DEFAULT_OUTPUT_PATH = ROOT / "xlsx" / "mixing_efficiency_out.xlsx"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Analyze mixing efficiency on simulated sessions")
    parser.add_argument(
        "--xlsx-path",
        type=Path,
        default=None,
        help=(
            "Roster xlsx path. If omitted, uses ROUNDNET_PLAYERS_XLSX env var; "
            "otherwise prompts interactively."
        ),
    )
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH)
    parser.add_argument("--num-sessions", type=int, default=1000)
    parser.add_argument("--min-players", type=int, default=10)
    parser.add_argument("--max-players", type=int, default=18)
    parser.add_argument("--num-rounds", type=int, default=4)
    parser.add_argument("--first-seed", type=int, default=0)
    parser.add_argument("--last-seed", type=int, default=9)
    parser.add_argument("--num-iter", type=int, default=435)
    parser.add_argument("--global-seed", type=int, default=42)
    parser.add_argument("--weight-same-teammate", type=int, default=5)
    parser.add_argument("--never-met-bonus-per-player", type=int, default=2)
    parser.add_argument("--never-met-bonus-cap", type=int, default=4)
    parser.add_argument("--progress-every", type=int, default=25)
    parser.add_argument("--quiet", action="store_true")
    return parser


def _resolve_xlsx_path(cli_value: Path | None) -> Path:
    """Resolve roster xlsx path from CLI, env var, or interactive prompt."""
    if cli_value is not None:
        resolved = cli_value
    else:
        env_value = os.getenv("ROUNDNET_PLAYERS_XLSX", "").strip()
        if env_value:
            resolved = Path(env_value)
        else:
            if not sys.stdin.isatty():
                raise RuntimeError(
                    "Missing roster xlsx path. Provide --xlsx-path or set "
                    "ROUNDNET_PLAYERS_XLSX in non-interactive environments."
                )
            user_value = input(
                "Path to roster xlsx "
                f"[{DEFAULT_XLSX_PATH}]: "
            ).strip()
            resolved = Path(user_value) if user_value else DEFAULT_XLSX_PATH

    if not resolved.exists():
        raise FileNotFoundError(
            f"Roster xlsx not found: {resolved}. "
            "Provide a valid --xlsx-path or ROUNDNET_PLAYERS_XLSX."
        )

    return resolved


def _summary_sheet(config: SimulationConfig, batch) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "run_id": datetime.now(timezone.utc).strftime("mixing-%Y%m%dT%H%M%SZ"),
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "roster_path": str(config.xlsx_path),
                "num_sessions_requested": batch.num_sessions_requested,
                "num_sessions_completed": batch.num_sessions_completed,
                "sessions_failed": batch.num_sessions_failed,
                "global_seed": config.global_seed,
                "first_seed": config.first_seed,
                "last_seed": config.last_seed,
                "num_iter": config.num_iter,
                "min_players": config.min_players,
                "max_players": config.max_players,
                "num_rounds": config.num_rounds,
                "type_preferences": ",".join(config.type_preferences),
                "gender_preferences": ",".join(config.gender_preferences),
                "spectrum": config.spectrum,
                "weight_same_teammate": config.weight_same_teammate,
                "never_met_bonus_per_player": config.never_met_bonus_per_player,
                "never_met_bonus_cap": config.never_met_bonus_cap,
            }
        ]
    )


def _print_console_highlights(session_metrics_df: pd.DataFrame) -> None:
    if session_metrics_df.empty:
        print("No valid session generated.")
        return

    m_co = float(session_metrics_df["mean_co_coverage"].mean())
    m_opp = float(session_metrics_df["mean_opp_coverage"].mean())
    m_comp = float(session_metrics_df["mean_composite_indicator"].mean())

    print("\n========== MIXING SUMMARY ==========")
    print(f"Mean co-participant coverage: {m_co:.4f}")
    print(f"Mean opponent coverage:       {m_opp:.4f}")
    print(f"Mean composite indicator:     {m_comp:.4f}")

    if m_co < 0.5:
        print("Interpretation: average co-participant exposure is below 50% of reachable opportunities.")
    else:
        print("Interpretation: average co-participant exposure is at or above 50% of reachable opportunities.")
    print("====================================\n")


def main() -> None:
    args = _build_parser().parse_args()
    roster_path = _resolve_xlsx_path(args.xlsx_path)

    config = SimulationConfig(
        xlsx_path=roster_path,
        num_sessions=args.num_sessions,
        min_players=args.min_players,
        max_players=args.max_players,
        num_rounds=args.num_rounds,
        first_seed=args.first_seed,
        last_seed=args.last_seed,
        num_iter=args.num_iter,
        global_seed=args.global_seed,
        weight_same_teammate=args.weight_same_teammate,
        never_met_bonus_per_player=args.never_met_bonus_per_player,
        never_met_bonus_cap=args.never_met_bonus_cap,
        verbose=not args.quiet,
        progress_every=args.progress_every,
    )

    batch = run_simulations(config)

    per_player_session_rows = []
    for result in batch.results:
        if result.session is None:
            continue
        per_player_session_rows.extend(
            compute_per_player_per_session_rows(
                session=result.session,
                sampled_names=result.sampled_names,
                session_idx=result.session_idx,
                chosen_seed=result.chosen_seed,
            )
        )

    per_player_session_df = pd.DataFrame(per_player_session_rows)
    session_metrics_df = build_session_metrics_df(per_player_session_df)
    per_player_agg_df = build_per_player_aggregated_df(per_player_session_df, batch.roster_df)
    gender_summary_df = build_gender_summary_df(per_player_agg_df)
    by_size_df = build_session_size_summary_df(session_metrics_df)
    summary_df = _summary_sheet(config, batch)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(args.output, engine="openpyxl") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)
        session_metrics_df.to_excel(writer, sheet_name="Session Metrics", index=False)
        per_player_session_df.to_excel(writer, sheet_name="Per Player Session", index=False)
        per_player_agg_df.to_excel(writer, sheet_name="Per Player", index=False)
        gender_summary_df.to_excel(writer, sheet_name="Gender Summary", index=False)
        by_size_df.to_excel(writer, sheet_name="By Session Size", index=False)

    print(f"Results written to: {args.output}")
    _print_console_highlights(session_metrics_df)


if __name__ == "__main__":
    main()
