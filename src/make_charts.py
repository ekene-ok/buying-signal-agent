"""Charts for the README, from results/. Run with CHART_THEME=dark as well for the dark-mode versions."""
from pathlib import Path
import sys
import matplotlib
import pandas as pd

matplotlib.rcParams["text.parse_math"] = False
sys.path.insert(0, str(Path(__file__).resolve().parent))
import brand_style as b

ROOT = Path(__file__).resolve().parents[1]
RES, OUT = ROOT / "results", ROOT / "charts"
HL = b.PROJECT["buying-signal-agent"]
SRC = "240 made-up LinkedIn and X posts for a fictional AI bookkeeping startup"
NAMES = {"keywords": "Keyword alert", "keywords_and_rules": "Keywords plus rules", "agent": "Rules plus agent"}
SUBS = {"keywords": "any bookkeeping word", "keywords_and_rules": "drops vendors, students, job seekers",
        "agent": "reads each post against a rubric"}


def main():
    OUT.mkdir(exist_ok=True)
    c = pd.read_csv(RES / "method_comparison.csv").set_index("method")
    has_agent = "agent" in c.index
    order = [m for m in ["agent", "keywords_and_rules", "keywords"] if m in c.index]
    best = order[0]

    # 1. Posts a salesperson reads for every real buyer found
    vals = [c.loc[m, "posts_read_per_buyer"] for m in order]
    title = (f"The agent cut reading to {c.loc['agent', 'posts_read_per_buyer']:.1f} posts per real buyer, "
             f"against {c.loc['keywords', 'posts_read_per_buyer']:.1f} for a keyword alert") if has_agent else \
            (f"Simple rules halve the posts a salesperson reads to find each buyer, "
             f"from {vals[-1]:.1f} to {vals[0]:.1f}")
    fig, ax = b.chart(height=1.2 + 1.0 * len(order), label_in=2.2)
    b.titles(fig, title, "Flagged posts a person has to read for each real buyer found (1.0 would mean no false alarms)")
    b.hbar(ax, [NAMES[m] for m in order], vals, {0}, lambda v: f"{v:.1f}", HL, room=0.6,
           sublabels=[SUBS[m] for m in order])
    b.note_after(ax, f"{vals[0]:.1f}", f"found {c.loc[best, 'buyers_found']} of {c.loc[best, 'real_buyers']} buyers")
    b.credit(fig, SRC)
    b.save(fig, OUT / "01_posts_read_per_buyer.png")

    # 2. What the false alarms are after the rules, and what the agent cleared
    f = pd.read_csv(RES / "flags.csv")
    label = {"joke": "Jokes about tax season", "already_solved": "Owners whose books are sorted",
             "off_topic": "Off-topic owner posts"}
    left = f[f.keywords_and_rules & (f.true_buyer == 0)].true_signal.value_counts().sort_values(ascending=False)
    names = [label.get(k, k) for k in left.index]
    if has_agent:
        after = f[f.agent & (f.true_buyer == 0)].true_signal.value_counts().reindex(left.index).fillna(0)
        fig, ax = b.chart(height=1.6 + 1.0 * len(left), label_in=2.6)
        b.titles(fig, f"The agent cleared {int(left.sum() - after.sum())} of the {int(left.sum())} false alarms "
                      "the rules left behind",
                 "Posts flagged that are not real buyers, after the rules and after the agent")
        b.paired_hbar(ax, names, list(left.values), list(after.values), {0, 1}, lambda v: f"{int(v)}", HL,
                      names=("After rules", "After agent"))
    else:
        fig, ax = b.chart(height=1.2 + 0.8 * len(left), label_in=2.6)
        b.titles(fig, "After the rules, the false alarms are posts only a careful reader can sort out",
                 "Posts flagged by keywords plus rules that are not real buyers")
        b.hbar(ax, names, list(left.values), {0, 1}, lambda v: f"{int(v)}", HL, room=0.4)
    b.credit(fig, SRC)
    b.save(fig, OUT / "02_false_alarms_left.png")

if __name__ == "__main__":
    main()
