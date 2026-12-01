"""Run: python -m pytest tests"""
from pathlib import Path
import json
import subprocess
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import signals


def run(script):
    subprocess.run([sys.executable, f"src/{script}"], cwd=ROOT, check=True, capture_output=True)


def test_posts_reproduce():
    run("generate_posts.py")
    p = pd.read_csv(ROOT / "data" / "posts.csv")
    assert len(p) == 240 and p.true_buyer.sum() == 54


def test_rules_never_drop_a_real_buyer():
    p = pd.read_csv(ROOT / "data" / "posts.csv")
    dropped = p.apply(lambda r: signals.excluded(r.headline, r.text), axis=1)
    assert not (dropped & (p.true_buyer == 1)).any()


def test_rules_drop_obvious_non_buyers():
    assert signals.excluded("Accounting student", "Debits and credits finally make sense!")
    assert signals.excluded("Head of Growth, BooksBot", "Book a demo with BooksBot today!")
    assert not signals.excluded("Owner, Copper Kettle Cafe", "Three months of receipts in a shoebox.")


def test_reply_parser_handles_extra_text():
    out = signals.parse_reply('Here you go: {"buyer": true, "score": 82, "signal": "pain", "reason": "r", "first_line": "f"}')
    assert out["buyer"] is True and out["score"] == 82


def test_comparison_numbers():
    run("evaluate.py")
    c = pd.read_csv(ROOT / "results" / "method_comparison.csv").set_index("method")
    assert c.loc["keywords", "posts_read_per_buyer"] == 3.85
    assert c.loc["keywords_and_rules", "posts_read_per_buyer"] == 1.87
    assert c.loc["agent", "buyers_found"] == 54 and c.loc["agent", "false_alarms"] == 1


def test_n8n_workflow_uses_the_same_prompt_and_rules():
    run("build_n8n.py")
    wf = json.loads((ROOT / "n8n" / "buying_signal_workflow.json").read_text())
    code = next(n for n in wf["nodes"] if n["name"] == "Filter posts and build requests")["parameters"]["jsCode"]
    assert json.dumps(signals.PROMPT) in code and json.dumps(signals.EXCLUDE_TEXT) in code
    names = [n["name"] for n in wf["nodes"]]
    assert set(wf["connections"]) == set(names[:-1])
