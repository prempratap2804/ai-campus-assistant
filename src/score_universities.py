import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "universities"

data = json.loads((FOLDER / "input.json").read_text(encoding="utf-8"))
for row in data:
    row["ai_evidence_points"] = {0: 0, 1: 10, 2: 20}[row["ai_level"]]
    row["nirf_points"] = round(.8 * row["nirf_score"], 3)
    row["fit_score"] = round(row["nirf_points"] + row["ai_evidence_points"], 3)
data.sort(key=lambda r: (-r["fit_score"], r["nirf_rank"], r["name"]))
for rank, row in enumerate(data, 1):
    row["fit_rank"] = rank
    row["evidence_definition"] = {
        0: "No verified AI teaching evidence",
        1: "Computing curriculum lists AI or ML courses",
        2: "Named AI, ML or data science degree or specialization"}[row["ai_level"]]
with (FOLDER / "ranking.csv").open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=["fit_rank"] + [k for k in data[0] if k != "fit_rank"])
    writer.writeheader()
    writer.writerows(data)
print(f"Wrote {len(data)} universities.")
