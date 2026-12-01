# Can an AI agent spot small businesses ready to buy, from what they post?

**In one line:** yes, on test posts. The agent found all 54 real buyers among 240 posts with one false alarm, so a salesperson reads 1.0 posts per buyer instead of 3.9.

Owners often say in public when their books are a mess, when they are switching tools, or when they just raised money. This project builds a small agent that spots those posts for Tallybook, a made-up AI bookkeeping startup. It uses 240 made-up LinkedIn and X posts where I know who the real buyers are, so every method can be checked. Nothing is sent to anyone: the agent hands a ranked list to a person.

## What I found

- **A keyword alert drowns you:** it caught all 54 real buyers, but flagged 208 posts. That is almost 4 posts to read for every buyer
- **Six simple rules halve the work:** dropping students, recruiters, job seekers, other vendors and big companies cut it to 101 posts, with no buyer lost
- **The agent clears almost all of the rest:** of the 47 false alarms left after the rules, it set aside 46. These were jokes about tax season and owners whose books are already sorted
- **It also says why:** each lead comes with the type of signal, a one-line reason and a friendly first line for a reply. It named the right type of signal for all 54 buyers

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/01_posts_read_per_buyer_dark.png">
  <img alt="The agent cut reading to 1.0 posts per real buyer, against 3.9 for a keyword alert" src="charts/01_posts_read_per_buyer.png">
</picture>

**How to read it:** each bar is how many flagged posts a salesperson reads to find one real buyer. Shorter is better, and 1.0 means almost nothing is wasted.

## What I'd do

1. **Start with rules, not AI.** Remove the obvious non-buyers first; it is free and loses no one
2. **Let the agent read only what is left,** and score each post on pain, intent, fit and urgency, with a one-line reason
3. **Test it on real posts before trusting it.** These made-up posts are easier than real ones, so check a few hundred real posts by hand first, and keep a person deciding who to contact

## Words used here

- **Buying signal:** a post that suggests someone may want to buy soon
- **False alarm:** a flagged post from someone who is not a real buyer
- **Agent:** a program that uses AI to read and score each post against written instructions

<details>
<summary><b>The full analysis: method, detail and how to run it</b> (for technical readers)</summary>

### Data

`src/generate_posts.py` (seed 42) writes 240 posts to `data/posts.csv`. About one in five comes from a likely buyer, in five kinds: pain with bookkeeping, switching tools, asking for a recommendation, a growth event (funding, a new location, first hires), and small accounting firms overloaded with clients. The rest are the noise a keyword search also catches: job seekers, other vendors' ads, accountants selling their services, students, jokes, large companies, owners whose problem is already solved, recruiters and off-topic posts. Posts are built from templates with varied details, so some read alike.

### The three methods

| Method | What it does |
|---|---|
| Keyword alert | Flags any post with a bookkeeping word or hashtag (`src/signals.py`, `KEYWORDS`) |
| Keywords plus rules | Drops authors whose headline or post marks them as students, recruiters, job seekers, vendors, accountants selling services or very large companies (`EXCLUDE_HEADLINE`, `EXCLUDE_TEXT`) |
| Rules plus agent | Every post that passes the rules (117 of 240) is read by Claude against a rubric (`PROMPT`) and gets a buyer flag, a 0 to 100 score, a signal type, a one-line reason and a suggested first line. Scores of 70 or more go on the lead list |

### Results

| Method | Flagged | Buyers found (of 54) | False alarms | Posts read per buyer |
|---|---|---|---|---|
| Keyword alert | 208 | 54 | 154 | 3.85 |
| Keywords plus rules | 101 | 54 | 47 | 1.87 |
| Rules plus agent (score 70+) | 55 | 54 | 1 | 1.02 |

The agent run used `claude-haiku-5-5` on the 117 posts that pass the rules: about 53,000 input and 18,000 output tokens in total, a few minutes end to end. Every real buyer scored 70 or more; the median non-buyer scored 8. The signal type it chose matched the planted one for all 54 buyers.

The one false alarm is a cafe owner joking about a shoebox of receipts, ending "(Asking for a friend. The friend is me.)". It is labelled a joke, but a person could fairly read it as real pain. See every lead with its reason and suggested first line in [results/lead_digest.md](results/lead_digest.md).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/02_false_alarms_left_dark.png">
  <img alt="After the rules, the false alarms are posts only a careful reader can sort out" src="charts/02_false_alarms_left.png">
</picture>

### Run the agent yourself

1. Get a Claude API key: sign in at platform.claude.com, add a few dollars of credit under Settings, Billing, then create a key under Settings, API keys
2. Set it in your terminal (never commit it):

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="sk-ant-..."     # Windows PowerShell: $env:ANTHROPIC_API_KEY="sk-ant-..."
python src/run_agent.py --limit 20         # quick test
python src/run_agent.py                    # all 117 posts that pass the rules
python src/evaluate.py                     # adds the agent to the comparison and writes the lead digest
python src/make_charts.py && CHART_THEME=dark python src/make_charts.py
```

Replies are saved to `results/agent_scores.csv`, so a second run only scores new posts. `results/lead_digest.md` lists the leads, strongest first, each with the reason and a suggested first line. The model defaults to `claude-haiku-5-5`; set `CLAUDE_MODEL` to use another.

### Run it in n8n

`n8n/buying_signal_workflow.json` is the same flow as five n8n nodes, built from the same rules and prompt by `src/build_n8n.py`. [n8n/SETUP.md](n8n/SETUP.md) walks through adding the key, importing the workflow and sending the digest to Slack, email or a sheet.

### Using real posts

This demo uses made-up posts. A live version should read from approved sources, such as the X API, a Clay table, or exported Sales Navigator alerts. Scraping LinkedIn breaks its terms.

### Rebuild everything

```bash
python src/generate_posts.py
python src/evaluate.py
python src/build_n8n.py
python src/make_charts.py && CHART_THEME=dark python src/make_charts.py
python -m pytest tests
```

### What's in the repo

| Path | What it holds |
|---|---|
| `src/generate_posts.py` | The made-up posts and their true labels |
| `src/signals.py` | Keywords, rules and the agent's prompt |
| `src/run_agent.py` | Scores posts with Claude and caches the replies |
| `src/evaluate.py` | Compares the methods and writes the lead digest |
| `src/build_n8n.py`, `n8n/` | The n8n workflow and how to set it up |
| `src/make_charts.py`, `src/brand_style.py` | Charts, light and dark |
| `results/` | Every number in this README |
| `tests/` | Checks the rules never drop a real buyer and the n8n version matches the Python one |

### Limits

- The posts are made up and template-based, so both the rules and the agent do better here than they would on real posts. Treat 54 of 54 as proof the method works, not as a real-world hit rate
- The true labels are mine; on real posts, buyer intent is often unclear even to a person
- The agent's lead list should be checked by a person before anyone is contacted

### Tools

Python (pandas, matplotlib), the Claude API, n8n, pytest.

</details>

MIT licence. Made by [Ekene Okafor](https://linkedin.com/in/cnokafor).
