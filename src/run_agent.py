"""Scores every post that passes the rules with Claude, and saves each reply to results/agent_scores.csv.

Needs an API key in the ANTHROPIC_API_KEY environment variable. Replies are cached: run it again and it only
scores posts it has not scored yet.

Run: python src/run_agent.py            (all posts that pass the rules)
     python src/run_agent.py --limit 20 (a quick, cheap test)
"""
from pathlib import Path
import argparse
import os
import sys
import time
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import signals

MODEL = os.environ.get("CLAUDE_MODEL", "claude-haiku-5-5")
OUT = ROOT / "results" / "agent_scores.csv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY first. See the README, section 'Run the agent yourself'.")
    import anthropic
    client = anthropic.Anthropic()

    posts = pd.read_csv(ROOT / "data" / "posts.csv")
    todo = posts[~posts.apply(lambda r: signals.excluded(r.headline, r.text), axis=1)]
    done = pd.read_csv(OUT) if OUT.exists() else pd.DataFrame(columns=["post_id"])
    todo = todo[~todo.post_id.isin(done.post_id)]
    if args.limit:
        todo = todo.head(args.limit)
    print(f"Scoring {len(todo)} posts with {MODEL}")

    rows = []
    for r in todo.itertuples():
        for attempt in range(3):
            try:
                msg = client.messages.create(model=MODEL, max_tokens=1024,
                                             messages=[{"role": "user", "content": signals.prompt_for(r.headline, r.text)}])
                # Some models reply with a thinking block before the answer: read the text block only
                reply = next(b.text for b in msg.content if b.type == "text")
                out = signals.parse_reply(reply)
                rows.append({"post_id": r.post_id, "model": MODEL, **out,
                             "input_tokens": msg.usage.input_tokens, "output_tokens": msg.usage.output_tokens})
                break
            except Exception as e:                       # rate limits or a malformed reply: wait and try again
                if attempt == 2:
                    print(f"{r.post_id}: gave up ({e})")
                time.sleep(2 * (attempt + 1))
    OUT.parent.mkdir(exist_ok=True)
    pd.concat([done, pd.DataFrame(rows)], ignore_index=True).to_csv(OUT, index=False)
    print(f"Saved {len(rows)} new scores to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
