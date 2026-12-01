"""Builds n8n/buying_signal_workflow.json from the same rules and prompt the Python version uses,
so the two never drift apart.

The workflow: run by hand (or on a schedule) -> fetch the posts -> drop non-buyers by rule and build one request
per post -> score each post with Claude -> rank the likely buyers into a digest a person reviews.

Run: python src/build_n8n.py
"""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import signals

POSTS_URL = "https://raw.githubusercontent.com/ekene-ok/buying-signal-agent/main/data/posts.csv"
MODEL = "claude-haiku-5-5"
THRESHOLD = 70

PARSE_AND_FILTER = """// Turn the CSV into one item per post, drop clear non-buyers, and build the request for Claude.
// LIMIT keeps the first test cheap. Set it to 0 to score every post.
const LIMIT = 20;
const MODEL = %(model)s;
const EXCLUDE_HEADLINE = %(xh)s;
const EXCLUDE_TEXT = %(xt)s;
const PROMPT = %(prompt)s;

function parseCsv(text) {
  const rows = []; let row = []; let field = ''; let quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (c === '"') { quoted = false; }
      else { field += c; }
    } else if (c === '"') { quoted = true; }
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\\n') { row.push(field); rows.push(row); row = []; field = ''; }
    else if (c !== '\\r') { field += c; }
  }
  if (field || row.length) { row.push(field); rows.push(row); }
  const head = rows.shift();
  return rows.filter(r => r.length === head.length).map(r => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}

const posts = parseCsv($input.first().json.data);
let keep = posts.filter(p => {
  const h = p.headline.toLowerCase(); const t = p.text.toLowerCase();
  return !EXCLUDE_HEADLINE.some(x => h.includes(x)) && !EXCLUDE_TEXT.some(x => t.includes(x));
});
if (LIMIT > 0) keep = keep.slice(0, LIMIT);

return keep.map(p => ({ json: {
  post_id: p.post_id, author: p.author, headline: p.headline, platform: p.platform, text: p.text,
  request_body: {
    model: MODEL, max_tokens: 1024,
    messages: [{ role: 'user', content: PROMPT.replace('{headline}', p.headline).replace('{text}', p.text) }],
  },
}}));
"""

RANK = """// Read Claude's JSON reply for each post, keep the likely buyers, and write a digest for a person to review.
const THRESHOLD = %(threshold)d;
const posts = $('Filter posts and build requests').all();
const leads = $input.all().map((r, i) => {
  // Some models reply with a thinking block before the answer: read the text block only
  const reply = r.json.content.find(b => b.type === 'text').text;
  const scored = JSON.parse(reply.slice(reply.indexOf('{'), reply.lastIndexOf('}') + 1));
  return { ...posts[i].json, ...scored };
}).filter(l => l.score >= THRESHOLD).sort((a, b) => b.score - a.score);

const digest = leads.map(l =>
  `${l.author}, ${l.headline} (${l.platform}, score ${l.score}, ${l.signal})\\n"${l.text}"\\nWhy: ${l.reason}\\nSuggested first line: ${l.first_line}`
).join('\\n\\n');

return [{ json: { lead_count: leads.length, digest, leads: leads.map(({ request_body, ...l }) => l) } }];
"""


def node(name, type_, version, x, params, **extra):
    return {"parameters": params, "name": name, "type": type_, "typeVersion": version, "position": [x, 300], **extra}


def main():
    code1 = PARSE_AND_FILTER % {"model": json.dumps(MODEL), "xh": json.dumps(signals.EXCLUDE_HEADLINE),
                                "xt": json.dumps(signals.EXCLUDE_TEXT), "prompt": json.dumps(signals.PROMPT)}
    nodes = [
        node("Run it", "n8n-nodes-base.manualTrigger", 1, 0, {}),
        node("Get posts", "n8n-nodes-base.httpRequest", 4.2, 220,
             {"url": POSTS_URL, "options": {"response": {"response": {"responseFormat": "text"}}}}),
        node("Filter posts and build requests", "n8n-nodes-base.code", 2, 440, {"jsCode": code1}),
        node("Score with Claude", "n8n-nodes-base.httpRequest", 4.2, 660, {
            "method": "POST", "url": "https://api.anthropic.com/v1/messages",
            "authentication": "genericCredentialType", "genericAuthType": "httpHeaderAuth",
            "sendHeaders": True,
            "headerParameters": {"parameters": [{"name": "anthropic-version", "value": "2023-06-01"}]},
            "sendBody": True, "specifyBody": "json", "jsonBody": "={{ JSON.stringify($json.request_body) }}",
            "options": {"batching": {"batch": {"batchSize": 5, "batchInterval": 2000}}}}),
        node("Rank likely buyers", "n8n-nodes-base.code", 2, 880, {"jsCode": RANK % {"threshold": THRESHOLD}}),
    ]
    order = [n["name"] for n in nodes]
    connections = {a: {"main": [[{"node": b, "type": "main", "index": 0}]]} for a, b in zip(order, order[1:])}
    wf = {"name": "Buying signal agent (Tallybook demo)", "nodes": nodes, "connections": connections,
          "settings": {"executionOrder": "v1"}}
    out = ROOT / "n8n" / "buying_signal_workflow.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(wf, indent=2) + "\n")
    print(f"Wrote {out.relative_to(ROOT)} with {len(nodes)} nodes")


if __name__ == "__main__":
    main()
