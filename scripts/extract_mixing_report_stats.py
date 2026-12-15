from pathlib import Path
import json
import pandas as pd

p = Path("xlsx") / "mixing_efficiency_out.xlsx"

summary = pd.read_excel(p, sheet_name="Summary")
sess = pd.read_excel(p, sheet_name="Session Metrics")
per = pd.read_excel(p, sheet_name="Per Player")
gender = pd.read_excel(p, sheet_name="Gender Summary")
size = pd.read_excel(p, sheet_name="By Session Size")

out = {
    "summary": summary.to_dict(orient="records")[0],
    "session_rows": int(len(sess)),
    "session_means": sess[["mean_play_rate", "mean_co_coverage", "mean_opp_coverage", "mean_composite_indicator"]].mean().to_dict(),
    "session_percentiles": sess["mean_composite_indicator"].quantile([0.05, 0.25, 0.5, 0.75, 0.95]).to_dict(),
    "gender": gender.to_dict(orient="records"),
    "by_size": size.to_dict(orient="records"),
    "per_player_worst": per.sort_values("composite_indicator_mean").head(10)[[
        "Name", "Gender", "Level", "sessions_participated", "mean_play_rate",
        "mean_co_coverage", "mean_opp_coverage", "composite_indicator_mean"
    ]].to_dict(orient="records"),
    "per_player_best": per.sort_values("composite_indicator_mean", ascending=False).head(10)[[
        "Name", "Gender", "Level", "sessions_participated", "mean_play_rate",
        "mean_co_coverage", "mean_opp_coverage", "composite_indicator_mean"
    ]].to_dict(orient="records"),
}

print(json.dumps(out, ensure_ascii=False))
