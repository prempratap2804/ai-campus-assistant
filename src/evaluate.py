"""Run both retrieval settings and export transparent automatic scores."""
import argparse
import csv
import json
import re
import time
from pathlib import Path
from statistics import mean

from assistant import ROOT, LocalModel, Retriever, paths


def has_term(answer, group):
    return any(re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", answer, re.I)
               for t in group.split("|"))


def grade(q, answer, passages):
    abstained = "not found in the document" in answer.lower()
    cited = {int(n) for n in re.findall(r"\[p\.(\d+)\]", answer, re.I)}
    retrieved = {p["page"] for p in passages}
    valid = bool(cited & retrieved & set(q["pages"]))
    if q["type"] == "absent":
        return int(abstained), int(not abstained), sorted(cited)
    correct = not abstained and valid and all(has_term(answer, g) for g in q["required_terms"])
    # This is a conservative review flag, not a definitive hallucination judgment.
    review = int(not abstained and (not cited or not cited <= retrieved))
    return int(correct), review, sorted(cited)


def main():
    parser = argparse.ArgumentParser()
    paths(parser)
    args = parser.parse_args()
    questions = json.loads((ROOT / "evaluation/questions.json").read_text(encoding="utf-8"))
    retrieval = Retriever()
    out = ROOT / "evaluation"
    rows = []
    with LocalModel(args.server, args.model) as model:
        for k in (1, 3):
            for q in questions:
                start = time.perf_counter()
                passages = retrieval.search(q["question"], k)
                answer = model.answer(q["question"], passages)
                seconds = time.perf_counter() - start
                score, flag, cited = grade(q, answer, passages)
                rows.append({"top_k": k, "id": q["id"], "type": q["type"],
                             "question": q["question"], "answer": answer,
                             "reference_pages": "|".join(map(str, q["pages"])),
                             "required_terms": "; ".join(q["required_terms"]),
                             "retrieved_pages": "|".join(str(p["page"]) for p in passages),
                             "cited_pages": "|".join(map(str, cited)),
                             "auto_correct": score, "unsupported_review_flag": flag,
                             "seconds": round(seconds, 3), "manual_correct": "",
                             "manual_unsupported": "", "review_notes": ""})
                print(f"k={k} question={q['id']} score={score} time={seconds:.1f}s", flush=True)
        peak = round(model.peak_mb, 1)
    with (out / "results.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = []
    for k in (1, 3):
        subset = [r for r in rows if r["top_k"] == k]
        summary.append({"top_k": k, "questions": len(subset),
                        "automatic_accuracy": round(mean(r["auto_correct"] for r in subset), 4),
                        "mean_seconds": round(mean(r["seconds"] for r in subset), 3),
                        "unsupported_review_flag_rate": round(mean(r["unsupported_review_flag"] for r in subset), 4),
                        "server_peak_rss_mb_entire_session": peak})
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
