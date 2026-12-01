"""The three ways of finding buyers, and the prompt the agent uses.

1. Keywords: flag any post that mentions bookkeeping words. This is what a simple social listening alert does
2. Keywords plus rules: the same, after removing authors who are clearly not buyers (students, recruiters,
   job seekers, other vendors, accountants selling their own services, very large companies)
3. Agent: the rules, then Claude reads each remaining post and scores it against a short rubric

The agent never contacts anyone. It produces a ranked list that a person reviews.
"""
import re

KEYWORDS = ["bookkeep", "books", "receipt", "reconcil", "quickbooks", "xero", "accountant", "accounting", "tax season",
            "month-end", "payroll", "finance stack", "back office", "categoriz", "spreadsheet"]

# Authors to drop before anything is scored. Each rule is a phrase in the author's headline or the post.
EXCLUDE_HEADLINE = ["student", "recruiter", "open to work", "head of growth", "cpa,", "vp finance", "global"]
EXCLUDE_TEXT = ["book a demo", "free trial", "we're hiring", "hiring:", "open to new opportunities",
                "looking for my next", "message me to book", "room for three new"]

PROMPT = """You find likely buyers for Tallybook, an AI bookkeeping product for small businesses (1 to 200 people) \
and for small accounting firms that keep books for them.

Read one public post and its author's headline. Decide whether the author looks ready to buy now.

Count as a buyer:
- a small business owner or founder in pain with bookkeeping, receipts, month-end or tax prep
- someone switching away from their current tool or asking for a recommendation
- a growth event that makes the books harder (funding, new location, first hires)
- an owner or partner of a small accounting firm struggling with client volume or hiring

Not a buyer: job seekers, recruiters, students, other software vendors, accountants selling their own services, \
large companies (over 200 people), jokes, and people who say the problem is already solved.

Reply with JSON only, no other text:
{"buyer": true or false, "score": 0 to 100, "signal": "pain" | "switching" | "recommendation" | "growth" | \
"firm_overload" | "none", "reason": "one short sentence", "first_line": "one friendly opening line for a reply, \
under 25 words, that refers to what they wrote and does not pitch"}

Headline: {headline}
Post: {text}"""


def keyword_hit(text):
    t = text.lower()
    return any(k in t for k in KEYWORDS)


def excluded(headline, text):
    h, t = headline.lower(), text.lower()
    return any(x in h for x in EXCLUDE_HEADLINE) or any(x in t for x in EXCLUDE_TEXT)


def prompt_for(headline, text):
    return PROMPT.replace("{headline}", headline).replace("{text}", text)


def parse_reply(reply):
    """Pull the JSON object out of the model's reply, even if it adds stray text around it."""
    import json
    m = re.search(r"\{.*\}", reply, re.S)
    if not m:
        raise ValueError(f"No JSON in reply: {reply[:120]}")
    out = json.loads(m.group(0))
    out["buyer"] = bool(out.get("buyer"))
    out["score"] = int(out.get("score", 0))
    return out
