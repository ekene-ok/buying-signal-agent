"""Checks each method against the true labels and writes the lead list a salesperson would review.

Writes results/method_comparison.csv, results/flags.csv and results/lead_digest.md.
The agent is included once results/agent_scores.csv covers every post that passes the rules.

Run: python src/evaluate.py
"""
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import signals

AGENT_THRESHOLD = 70      # agent score at or above this goes on the lead list
RES = ROOT / "results"


def flags():
    p = pd.read_csv(ROOT / "data" / "posts.csv")
    p["keywords"] = p.text.map(signals.keyword_hit)
    p["excluded_by_rules"] = p.apply(lambda r: signals.excluded(r.headline, r.text), axis=1)
    p["keywords_and_rules"] = p.keywords & ~p.excluded_by_rules
    agent_file = RES / "agent_scores.csv"
    has_agent = False
    if agent_file.exists():
        a = pd.read_csv(agent_file).drop_duplicates("post_id", keep="last")
        needed = set(p.loc[~p.excluded_by_rules, "post_id"])
        has_agent = needed <= set(a.post_id)
        p = p.merge(a[["post_id", "score", "signal", "reason", "first_line"]], on="post_id", how="left")
        p["agent"] = ~p.excluded_by_rules & (p.score.fillna(0) >= AGENT_THRESHOLD)
    return p, has_agent


def compare(p, methods):
    buyers = int(p.true_buyer.sum())
    rows = []
    for m in methods:
        flagged = int(p[m].sum())
        hits = int((p[m] & (p.true_buyer == 1)).sum())
        rows.append({"method": m, "posts": len(p), "real_buyers": buyers, "flagged": flagged, "buyers_found": hits,
                     "share_of_buyers_found": round(hits / buyers, 3),
                     "share_of_flags_that_are_buyers": round(hits / flagged, 3) if flagged else 0.0,
                     "false_alarms": flagged - hits,
                     "posts_read_per_buyer": round(flagged / hits, 2) if hits else None})
    return pd.DataFrame(rows)


def digest(p, has_agent):
    lines = ["# Lead digest", "", "Made-up posts for Tallybook, a fictional AI bookkeeping startup. "
             "Nothing here is sent automatically: a person reads each lead and decides whether to reply.", ""]
    if not has_agent:
        lines += ["The agent has not been run yet. Add an API key and run `python src/run_agent.py`, then this file "
                  "lists the agent's ranked leads with its reason and a suggested first line.", "",
                  "## Posts flagged by keywords and rules (unranked)", ""]
        for r in p[p.keywords_and_rules].itertuples():
            lines.append(f"- **{r.author}** ({r.headline}, {r.platform}): {r.text}")
        return "\n".join(lines) + "\n"
    top = p[p.agent].sort_values(["score", "post_id"], ascending=[False, True], kind="mergesort")
    lines += [f"{len(top)} leads scored {AGENT_THRESHOLD} or higher, strongest first.", ""]
    for r in top.itertuples():
        lines += [f"## {r.author}, {r.headline} ({r.platform}, score {int(r.score)}, {r.signal})", "",
                  f"> {r.text}", "", f"**Why:** {r.reason}", "", f"**Suggested first line:** {r.first_line}", ""]
    return "\n".join(lines)


def main():
    p, has_agent = flags()
    methods = ["keywords", "keywords_and_rules"] + (["agent"] if has_agent else [])
    RES.mkdir(exist_ok=True)
    c = compare(p, methods)
    c.to_csv(RES / "method_comparison.csv", index=False)
    cols = ["post_id", "true_buyer", "true_signal"] + methods
    p[cols].to_csv(RES / "flags.csv", index=False)
    (RES / "lead_digest.md").write_text(digest(p, has_agent))
    print(c.to_string(index=False))
    if not has_agent:
        print("\nAgent results not found yet: run src/run_agent.py with an API key to add them.")


if __name__ == "__main__":
    main()
