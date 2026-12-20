"""Score Juno grouping outputs the way the PRD's code would, then against golden labels.

Run from this folder:  python3 score.py
Writes digests/<run>.md (what the PM would see) and results.md (the scorecard).
No model calls: the grouping outputs were produced beforehand (see README.md).
"""
import json
from pathlib import Path

HERE = Path(__file__).parent
SETS = {
    "easy": ("reports.json", ["v1-s1", "v1-s2", "v1-s3", "v2-s1", "v2-s2", "v2-s3"]),
    "hard": ("reports-hard.json", ["hard-v1-s1", "hard-v1-s2", "hard-v1-s3",
                                   "hard-v2-s1", "hard-v2-s2", "hard-v2-s3"]),
}
# Pass B for each run is the next run with the same prompt (shuffled input, separate session).
def sibling(run):
    stem, seed = run.rsplit("-s", 1)
    return f"{stem}-s{int(seed) % 3 + 1}"

CONTROLS = {  # constructed known-bad outputs, with the sibling each one is checked against
    "control-a": ("hard", "hard-v1-s1"),  # pass B splits the merge
    "control-b": ("hard", "control-b"),   # compared with itself, standing in for a pass B that repeats the merge
}
JACCARD_MIN = 0.6
LEVELS = ["Low", "Medium", "High"]


def load_output(name):
    folder = "controls" if name.startswith("control") else "outputs"
    return json.loads((HERE / folder / f"{name}.json").read_text())


def accounts(ids, reports):
    return sorted({reports[i]["account"] for i in ids if reports[i]["account"] != "unattributed"})


def confidence(n_accounts, drop):
    level = 2 if n_accounts >= 3 else 1 if n_accounts == 2 else 0
    return LEVELS[max(level - 1, 0) if drop else level]


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b)


def check_partition(out, reports):
    seen = [i for t in out["themes"] for i in t["report_ids"]] + out["unthemed"]
    return sorted(seen) == sorted(reports) and len(seen) == len(set(seen))


def golden_merge_score(ids, reports):
    """Rubric 'One problem per theme', scored from golden labels: 5 clean, 3 one or two strays, 1 mixed."""
    labels = [reports[i]["golden"] for i in ids]
    counts = {l: labels.count(l) for l in set(labels)}
    real = [l for l, c in counts.items() if l != "none" and c >= 2]
    if len(real) >= 2:
        return 1
    strays = len(labels) - max(counts.values())
    return 5 if strays == 0 else 3


def score_run(name, set_name, sib_name):
    reports = {r["id"]: r for r in json.loads((HERE / SETS[set_name][0]).read_text())}
    out, sib = load_output(name), load_output(sib_name)
    rows = []
    for t in out["themes"]:
        ids = t["report_ids"]
        accts = accounts(ids, reports)
        best = max((jaccard(ids, s["report_ids"]) for s in sib["themes"]), default=0)
        unstable = len(accts) >= 2 and best < JACCARD_MIN
        split = []
        if unstable:  # tightened PRD: show pass B's split, never the merged reach
            for s in sib["themes"]:
                part = [i for i in ids if i in s["report_ids"]]
                if part:
                    split.append((s["name"], len(accounts(part, reports)), len(part)))
        twin = max(sib["themes"], key=lambda x: jaccard(ids, x["report_ids"]), default=None)
        self_flag = t["symptom_mismatch"] or t["inferred_merge"]
        # PRD 06 counts pass A's flag. pass_b_flag is reported only, to show how often the passes disagree
        pass_b_flag = (twin is not None and jaccard(ids, twin["report_ids"]) >= JACCARD_MIN
                       and (twin["symptom_mismatch"] or twin["inferred_merge"]))
        drop = self_flag or unstable
        rank_accounts = max((a for _, a, _ in split), default=len(accts))
        rows.append(dict(name=t["name"], ids=ids, accounts=len(accts), rank_accounts=rank_accounts,
                         reports=len(ids), conf=confidence(len(accts), drop), unstable=unstable,
                         best=best, split=split, self_flag=self_flag, pass_b_flag=pass_b_flag, drop=drop,
                         merge=golden_merge_score(ids, reports)))
    rows.sort(key=lambda r: (-r["rank_accounts"], -r["reports"], min(r["ids"])))
    top3 = rows[:3]
    doubt_ok = all(r["merge"] >= 3 or r["conf"] != "High" and r["drop"] for r in top3)
    return dict(name=name, partition=check_partition(out, reports), rows=rows, top3=top3,
                doubt_ok=doubt_ok, merge_min=min(r["merge"] for r in top3), unthemed=len(out["unthemed"]))


def render(res):
    lines = []
    t = res["top3"][0]
    lead = f"{t['name']}: {t['rank_accounts']} accounts, {t['reports']} reports"
    if t["unstable"]:
        lead = f"{t['name']} may be {len(t['split'])} problems. Largest part: {t['rank_accounts']} accounts"
    lines += [f"*Top signal:* {lead}.", ""]
    for n, r in enumerate(res["rows"], 1):
        evidence = ", ".join(r["ids"])
        tag = " (inference) NEEDS CLARIFICATION" if r["unstable"] else " (inference)" if r["drop"] else ""
        if r["unstable"]:
            parts = "; ".join(f"{p}: {a} accounts, {c} reports" for p, a, c in r["split"])
            lines.append(f"- {n}. *{r['name']}*: may be separate problems ({parts}). {r['conf']}. Evidence: {evidence}{tag}")
        else:
            lines.append(f"- {n}. *{r['name']}*: {r['accounts']} accounts, {r['reports']} reports. {r['conf']}. Evidence: {evidence}{tag}")
    lines += ["", f"_Searched: {sum(r['reports'] for r in res['rows']) + res['unthemed']} reports, {res['unthemed']} unthemed._"]
    return "\n".join(lines) + "\n"


def main():
    (HERE / "digests").mkdir(exist_ok=True)
    results = []
    for set_name, (_, runs) in SETS.items():
        for run in runs:
            results.append((set_name, score_run(run, set_name, sibling(run))))
    for name, (set_name, sib) in CONTROLS.items():
        results.append((set_name, score_run(name, set_name, sib)))
    md = ["# Eval results", "", "Generated by `score.py`. Golden scores come from hand labels in the reports files.", "",
          "| Run | Set | Partition valid | Top 3 one problem each (min score) | Doubt shown where needed | Flagged by pass A | Flagged by pass B | Unstable themes | Themes dropped a level |",
          "|---|---|---|---|---|---|---|---|---|"]
    for set_name, r in results:
        (HERE / "digests" / f"{r['name']}.md").write_text(render(r))
        flagged = [x["name"] for x in r["rows"] if x["self_flag"]]
        unstable = [x["name"] for x in r["rows"] if x["unstable"]]
        by_b = [x["name"] for x in r["rows"] if x["pass_b_flag"]]
        dropped = [f"{x['name']} ({x['conf']})" for x in r["rows"] if x["drop"]]
        md.append(f"| {r['name']} | {set_name} | {'yes' if r['partition'] else 'NO'} | {r['merge_min']} | "
                  f"{'yes' if r['doubt_ok'] else 'NO'} | {', '.join(flagged) or 'none'} | {', '.join(by_b) or 'none'} | {', '.join(unstable) or 'none'} | "
                  f"{', '.join(dropped) or 'none'} |")
    real = [r for _, r in results if not r["name"].startswith("control")]
    flagged = [x for r in real for x in r["rows"] if x["self_flag"]]
    total = sum(len(r["rows"]) for r in real)
    wrong = [x for x in flagged if x["merge"] < 5]
    md += ["", f"Self-flags (symptom mismatch or inferred merge) on real runs: {len(flagged)} of {total} themes, "
           f"{len(wrong)} of them on a theme the labels call mixed."]
    (HERE / "results.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))



def compare_judge():
    """Agreement between the model judge and the golden-label scores on the two dimensions code can score."""
    path = HERE / "judge" / "scores.json"
    if not path.exists():
        return
    golden = {}
    for set_name, (_, runs) in SETS.items():
        for run in runs:
            golden[run] = score_run(run, set_name, sibling(run))
    for name, (set_name, sib) in CONTROLS.items():
        golden[name] = score_run(name, set_name, sib)
    md = ["", "## Model judge against golden labels", "",
          "| Digest | Doubt shown: golden | Doubt shown: judge | One problem: golden | One problem: judge | Claims match: judge |",
          "|---|---|---|---|---|---|"]
    agree_doubt = agree_merge = 0
    scores = json.loads(path.read_text())
    for s in scores:
        g = golden[s["digest"]]
        gd = "yes" if g["doubt_ok"] else "no"
        agree_doubt += gd == s["doubt_shown"]
        agree_merge += abs(g["merge_min"] - int(s["one_problem_per_theme"])) <= 1
        md.append(f"| {s['digest']} | {gd} | {s['doubt_shown']} | {g['merge_min']} | {s['one_problem_per_theme']} | {s['claims_match_evidence']} |")
    md += ["", f"Doubt shown: judge agrees with golden on {agree_doubt} of {len(scores)}. "
           f"One problem per theme: within 1 point on {agree_merge} of {len(scores)}."]
    with open(HERE / "results.md", "a") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
    compare_judge()
