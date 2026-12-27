"""Apply the documented manual review to the recorded evaluation run."""
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
folder = ROOT / "evaluation"
normalized = (folder / "results.csv").read_text(encoding="utf-8-sig")
if hashlib.sha256(normalized.encode()).hexdigest() != "97e66405e33eee060a4ab31451a9365caa6f5a6f3ee4939456352e390a3ae2ce":
    raise SystemExit("This review applies only to the recorded run. Review new answers manually.")
# Each tuple lists fully correct IDs and unsupported claim IDs.
# Unsupported means an assertion is not supported by its cited page.
labels = {
    1: ({1, 2, 3, 4, 10, 11, 13, 15, 21, 22, 23, 24, 25}, {6, 7, 8, 18, 20}),
    3: ({1, 3, 5, 11, 12, 13, 15, 21, 22, 23, 24, 25},
        {2, 4, 6, 7, 8, 10, 17, 18, 19, 20}),
}
with (folder / "results.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))
for row in rows:
    k, i = int(row["top_k"]), int(row["id"])
    correct, unsupported = labels[k]
    row["manual_correct"] = int(i in correct)
    row["manual_unsupported"] = int(i in unsupported)
    row["review_notes"] = ("Full answer and citation checked." if i in correct else
                           "Claim or citation unsupported by cited page." if i in unsupported else
                           "Incomplete, irrelevant or abstained; no unsupported claim counted.")
with (folder / "reviewed_results.csv").open("w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
summary = []
for k in (1, 3):
    subset = [r for r in rows if int(r["top_k"]) == k]
    summary.append({"top_k": k, "reviewed_accuracy": mean(r["manual_correct"] for r in subset),
                    "unsupported_claim_rate": mean(r["manual_unsupported"] for r in subset),
                    "mean_seconds": round(mean(float(r["seconds"]) for r in subset), 3)})
(folder / "reviewed_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print(json.dumps(summary, indent=2))
