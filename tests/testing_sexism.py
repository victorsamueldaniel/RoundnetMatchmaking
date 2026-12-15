#%%
"""
tests/testing_sexism.py
=======================
Checks whether the matchmaking algorithm benches women more frequently than men
on average across a large number of simulated sessions.

Usage:
    python tests/testing_sexism.py
    # roster path is requested interactively, or set ROUNDNET_PLAYERS_XLSX

Output:
    xlsx/played_and_benched_out.xlsx
        - Sheet "Per Player"    : per-player counts and bench rate
        - Sheet "Gender Summary": mean bench rate / games played / times benched
                                  grouped by gender

Methodology
-----------
* 1 000 sessions, each with 4 rounds:
      round 1 – balanced / mixed
      round 2 – balanced / open
      round 3 – level    / mixed
      round 4 – level    / open
* Each session uses between 10 and 18 players sampled randomly from the xlsx
  roster.  Player objects are always reconstructed from the original DataFrame
  (never reused), so happiness never bleeds across sessions.
* Session generation mirrors the webapp:  seeds 0-9, num_iter=435.  The
  happiness-reset that run_session_generation_with_seed_optimization already
  performs at the end is therefore included automatically.
* A fixed global random seed (42) makes results reproducible.
"""

import random
import os
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Make sure the package root is importable when the script is run directly.
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd

from core.algorithm import run_session_generation_with_seed_optimization
from core.data_loader import load_players_frame

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DEFAULT_XLSX_PATH = ROOT / "xlsx" / "inscription_niveau_spectre.xlsx"
NUM_SESSIONS = 100
MIN_PLAYERS = 10
MAX_PLAYERS = 18
NUM_ROUNDS = 4
TYPE_PREFERENCES = ["balanced", "balanced", "level", "level"]
GENDER_PREFERENCES = ["mixed", "open", "mixed", "open"]
FIRST_SEED = 0
LAST_SEED = 9
NUM_ITER = 435
GLOBAL_SEED = 42
OUTPUT_PATH = ROOT / "xlsx" / "played_and_benched_out.xlsx"


def _resolve_xlsx_path() -> Path:
    """Resolve roster xlsx path from env var or interactive prompt."""
    env_value = os.getenv("ROUNDNET_PLAYERS_XLSX", "").strip()
    if env_value:
        resolved = Path(env_value)
    else:
        if not sys.stdin.isatty():
            raise RuntimeError(
                "Missing roster xlsx path. Set ROUNDNET_PLAYERS_XLSX in "
                "non-interactive environments."
            )
        user_value = input(
            "Path to roster xlsx "
            f"[{DEFAULT_XLSX_PATH}]: "
        ).strip()
        resolved = Path(user_value) if user_value else DEFAULT_XLSX_PATH

    if not resolved.exists():
        raise FileNotFoundError(
            f"Roster xlsx not found: {resolved}. "
            "Provide an existing file or set ROUNDNET_PLAYERS_XLSX."
        )

    return resolved

#%%
def main():
    xlsx_path = _resolve_xlsx_path()

    # Keep roster sampling reproducible while isolating it from any internal
    # random.seed(...) calls inside session generation.
    rng = random.Random(GLOBAL_SEED)

    # ------------------------------------------------------------------
    # Load the full player roster once
    # ------------------------------------------------------------------
    df = load_players_frame(xlsx_path)
    all_names = list(df.index)
    print(f"Loaded {len(all_names)} players from roster.")

    if len(all_names) < MIN_PLAYERS:
        raise ValueError(
            f"Roster has only {len(all_names)} players; need at least {MIN_PLAYERS}."
        )

    # ------------------------------------------------------------------
    # Accumulators: keyed by player name
    # ------------------------------------------------------------------
    games_played_total: dict[str, int] = {name: 0 for name in all_names}
    times_benched_total: dict[str, int] = {name: 0 for name in all_names}
    sessions_participated: dict[str, int] = {name: 0 for name in all_names}

    # ------------------------------------------------------------------
    # Run 1 000 sessions
    # ------------------------------------------------------------------
    for session_idx in range(NUM_SESSIONS):
        print(f"  Session {session_idx + 1} / {NUM_SESSIONS} …")

        # Sample a random subset of players
        n_players = rng.randint(
            MIN_PLAYERS, min(MAX_PLAYERS, len(all_names))
        )
        sampled_names = rng.sample(all_names, n_players)
        sub_df = df.loc[sampled_names]

        # Generate the session (seeds 0-9, happiness reset is done internally)
        session, _ = run_session_generation_with_seed_optimization(
            df=sub_df,
            amount_of_rounds=NUM_ROUNDS,
            type_preferences=TYPE_PREFERENCES,
            gender_preferences=GENDER_PREFERENCES,
            first_seed=FIRST_SEED,
            last_seed=LAST_SEED,
            num_iter=NUM_ITER,
            print_progress=False,
            print_all_happiness=False,
        )

        if session is None:
            continue

        # Mark participation
        for name in sampled_names:
            sessions_participated[name] += 1

        # Count games played and benched per round
        for rnd in session.rounds:
            playing_names = {p.name for p in rnd.people_playing}
            benched_names = {p.name for p in rnd.not_playing}

            for name in playing_names:
                games_played_total[name] = games_played_total.get(name, 0) + 1
            for name in benched_names:
                times_benched_total[name] = times_benched_total.get(name, 0) + 1

    # ------------------------------------------------------------------
    # Build per-player summary DataFrame
    # ------------------------------------------------------------------
    rows = []
    for name in all_names:
        played = games_played_total[name]
        benched = times_benched_total[name]
        participated = sessions_participated[name]
        total_rounds = played + benched  # rounds the player was present
        bench_rate = (benched / total_rounds) if total_rounds > 0 else None

        rows.append(
            {
                "Name": name,
                "Gender": df.loc[name, "Gender"],
                "Level": df.loc[name, "Level"],
                "sessions_participated": participated,
                "games_played": played,
                "times_benched": benched,
                "total_rounds_present": total_rounds,
                "bench_rate": bench_rate,
            }
        )

    per_player_df = pd.DataFrame(rows).sort_values(
        ["Gender", "bench_rate"], ascending=[True, False]
    )

    # ------------------------------------------------------------------
    # Gender aggregate summary
    # ------------------------------------------------------------------
    summary_df = (
        per_player_df[per_player_df["total_rounds_present"] > 0]
        .groupby("Gender")
        .agg(
            player_count=("Name", "count"),
            mean_bench_rate=("bench_rate", "mean"),
            mean_games_played=("games_played", "mean"),
            mean_times_benched=("times_benched", "mean"),
            mean_sessions_participated=("sessions_participated", "mean"),
        )
        .reset_index()
    )

    # ------------------------------------------------------------------
    # Write to xlsx
    # ------------------------------------------------------------------
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(OUTPUT_PATH, engine="openpyxl") as writer:
        per_player_df.to_excel(writer, sheet_name="Per Player", index=False)
        summary_df.to_excel(writer, sheet_name="Gender Summary", index=False)

    print(f"\nResults written to: {OUTPUT_PATH}")

    # ------------------------------------------------------------------
    # Console summary
    # ------------------------------------------------------------------
    print("\n========== GENDER SUMMARY ==========")
    print(summary_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print("=====================================\n")

    female_row = summary_df[summary_df["Gender"] == "Female"]
    male_row = summary_df[summary_df["Gender"] == "Male"]
    if not female_row.empty and not male_row.empty:
        f_rate = float(female_row["mean_bench_rate"].iloc[0])
        m_rate = float(male_row["mean_bench_rate"].iloc[0])
        diff = f_rate - m_rate
        if diff > 0:
            print(
                f"Women are benched {diff:.4f} more on average ({f_rate:.4f} vs {m_rate:.4f})."
            )
        elif diff < 0:
            print(
                f"Men are benched {abs(diff):.4f} more on average ({m_rate:.4f} vs {f_rate:.4f})."
            )
        else:
            print("No difference in bench rates between genders.")


if __name__ == "__main__":
    main()
#%%
import pandas as pd
df = pd.read_excel(OUTPUT_PATH, sheet_name="Per Player")
# %%
import seaborn as sns
import numpy as np
from scipy.stats import pearsonr
import matplotlib.pyplot as plt

sns.barplot(data=df, x="Gender", y="bench_rate", hue="Gender", dodge=False)
plt.show()
#%%
sns.scatterplot(data=df, x="Level", y="bench_rate", hue="Gender")
sns.regplot(
    data=df,
    x="Level",
    y="bench_rate",
    scatter=False,
    ci=None,
    color="black",
    line_kws={"linewidth": 2, "label": "Best fit"},
)
plt.legend()
valid = df[["Level", "bench_rate"]].dropna()
x = valid["Level"].astype(float).to_numpy()
y = valid["bench_rate"].astype(float).to_numpy()
slope, intercept = np.polyfit(x, y, 1)
pearson_r, pearson_p = pearsonr(x, y)

stats_text = (
    f"Slope: {slope:.6f}\n"
    f"Y-intercept: {intercept:.6f}\n"
    f"Pearson r: {pearson_r:.6f}\n"
    f"p-value: {pearson_p:.3g}"
)

ax = plt.gca()
ax.text(
    0.02,
    0.98,
    stats_text,
    transform=ax.transAxes,
    va="top",
    ha="left",
    bbox=dict(boxstyle="round", facecolor="white", alpha=0.8),
)
plt.show()

print(f"Slope: {slope:.6f}")
print(f"Y-intercept: {intercept:.6f}")
# %%
