"""Made-up public posts for Tallybook, a fictional AI bookkeeping startup that sells to small businesses
and to the accounting firms that serve them.

Each post is written to look like something a person might share on LinkedIn or X. About one in five
is from someone who looks ready to buy; the rest are the noise a keyword search would also pick up:
job seekers, other vendors' ads, accountants selling tax returns, students, jokes about tax season,
big companies, and people who already solved the problem. The true label is stored with each post
so the agent can be checked against it.

Writes data/posts.csv. Run: python src/generate_posts.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
N_POSTS = 240
BUYER_SHARE = 0.22
ROOT = Path(__file__).resolve().parents[1]

FIRST = ["Maya", "Jordan", "Priya", "Sam", "Leah", "Omar", "Grace", "Kofi", "Nadia", "Ivan", "Chloe", "Diego",
         "Amara", "Tom", "Wei", "Fatima", "Luca", "Hannah", "Tunde", "Rosa", "Ben", "Aisha", "Marco", "Elena"]
LAST = ["Bell", "Okoro", "Shah", "Reyes", "Nguyen", "Haddad", "Kim", "Mensah", "Petrov", "Clarke", "Silva",
        "Adeyemi", "Moreau", "Brooks", "Chen", "Rahman", "Costa", "Walsh", "Osei", "Lopez"]
SHOPS = ["Maple & Rye Bakery", "Northside Physio", "Bright Path Tutoring", "Copper Kettle Cafe", "Harbor Lane Florals",
         "Summit HVAC", "Little Oak Daycare", "Pixel Forge Studio", "Greenleaf Landscaping", "Atlas Mobile Repair",
         "Blue Heron Yoga", "Riverbend Dental", "Ironside Fitness", "Lumen Creative", "Fernwood Pet Grooming"]
STARTUPS = ["Loopwise", "Fieldnote", "Stackhouse", "Parcel Lab", "Quill AI", "Brightwire", "Tandem Health"]
FIRMS = ["Okoro & Bell CPA", "Northgate Accounting", "Clearbook Advisors", "Kim Tax & Advisory", "Summit Ledger Partners"]
TOOLS = ["QuickBooks", "Xero", "spreadsheets", "Wave", "FreshBooks"]
VENDORS = ["LedgerLeap", "BooksBot", "CountWise", "Receiptly"]


def pick(rng, xs):
    return xs[int(rng.integers(len(xs)))]


def buyer(rng):
    shop, tool, n = pick(rng, SHOPS), pick(rng, TOOLS), int(rng.integers(3, 40))
    kind = rng.choice(["pain", "switching", "recommendation", "growth", "firm_overload"], p=[0.28, 0.2, 0.2, 0.17, 0.15])
    if kind == "pain":
        text = pick(rng, [
            f"Spent my whole Sunday matching receipts to bank transactions again. There has to be a better way to keep the books for a {n}-person shop.",
            f"Three months of receipts in a shoebox and our tax deadline is in six weeks. Never again. Running {shop} is the fun part, the bookkeeping is not.",
            f"Honest question for other owners: how many hours a month do you lose to bookkeeping? For me it's close to 15 and I resent every one of them.",
            f"Note to self: never let the books slide for a quarter again. Catching up on {tool} this week has eaten every evening.",
        ])
        headline = f"Owner, {shop}"
    elif kind == "switching":
        text = pick(rng, [
            f"Our {tool} setup is a mess after three years of workarounds. Has anyone moved to something more automated? Want it sorted before tax season.",
            f"Looking to replace {tool} for our books. {n} employees, two locations. What are people using that actually categorizes things properly?",
            f"We have outgrown {tool}. Month-end takes our office manager a full week. Open to suggestions on what to switch to.",
        ])
        headline = f"Founder, {shop}"
    elif kind == "recommendation":
        text = pick(rng, [
            f"Founders: what do you use for bookkeeping at around $1M in revenue? Our part-time bookkeeper is leaving in February.",
            f"Can anyone recommend a bookkeeping tool or service for a small {pick(rng, ['clinic', 'studio', 'trades business', 'cafe'])}? Need something that talks to our bank and payroll.",
            f"Our accountant just told us she's retiring. Small business owners, how did you find a good replacement, or did you automate it?",
        ])
        headline = f"Co-owner, {shop}"
    elif kind == "growth":
        startup = pick(rng, STARTUPS)
        text = pick(rng, [
            f"We just closed our seed round! Next on the list: hiring, a real finance stack and getting our books investor-ready.",
            f"Opened our second location this month. Exciting, and also our bookkeeping just doubled overnight. Time to fix our back office.",
            f"Hired our first five employees this quarter. Payroll, expenses and the books are now officially a real job. Figuring out the right setup.",
        ])
        headline = pick(rng, [f"CEO, {startup}", f"Owner, {shop}"])
    else:
        firm = pick(rng, FIRMS)
        text = pick(rng, [
            f"Our firm took on {n + 20} new small business clients this year and we are drowning in month-end cleanup. How are other firms handling the volume?",
            f"Can't find bookkeepers to hire, and client work keeps growing. Seriously looking at automation for the routine categorizing. Firms who did this, how did it go?",
            f"Tax season starts in eight weeks and half our clients still send receipts by email photo. There has to be a better workflow for small firms.",
        ])
        headline = f"Managing Partner, {firm}"
    return text, headline, kind, 1


def noise(rng):
    kind = rng.choice(["job_seeker", "vendor_ad", "accountant_selling", "student", "joke", "enterprise",
                       "already_solved", "recruiter", "off_topic"],
                      p=[0.12, 0.14, 0.13, 0.1, 0.13, 0.09, 0.1, 0.09, 0.1])
    shop, tool = pick(rng, SHOPS), pick(rng, TOOLS)
    if kind == "job_seeker":
        text = pick(rng, ["Excited to share that I'm looking for my next bookkeeping role! Five years of QuickBooks and Xero experience, open to remote.",
                          "After eight great years, I'm open to new opportunities in accounting and small business finance. Referrals welcome."])
        headline = "Bookkeeper | Open to work"
    elif kind == "vendor_ad":
        v = pick(rng, VENDORS)
        text = pick(rng, [f"Our new AI bookkeeping feature saves small businesses 10 hours a week. Book a demo with {v} today!",
                          f"Tired of tax season stress? {v} automates receipts, reconciliation and reporting. Free trial for small businesses."])
        headline = f"Head of Growth, {v}"
    elif kind == "accountant_selling":
        text = pick(rng, ["Tax season is coming. Message me to book your personal return before February fills up.",
                          "Small business owners: I still have room for three new bookkeeping clients this year. Send me a note."])
        headline = f"CPA, {pick(rng, FIRMS)}"
    elif kind == "student":
        text = pick(rng, ["Finished my accounting midterm. Debits and credits finally make sense!",
                          "Studying for the CPA exam and bank reconciliations are my new nemesis."])
        headline = "Accounting student"
    elif kind == "joke":
        text = pick(rng, ["Nothing like tax season to make you appreciate a shoebox full of receipts lol",
                          "My love language is a fully reconciled bank account.",
                          "Accountants in April are a different species. Respect."])
        headline = pick(rng, ["Marketing Manager", "Product Designer", f"Owner, {shop}"])
    elif kind == "enterprise":
        text = pick(rng, ["Our 4,000-person organization is rolling out a new ERP across 12 countries. Huge milestone for our finance transformation team.",
                          "Proud of our team for closing the books in four days across 30 entities this quarter."])
        headline = "VP Finance Transformation, Global Manufacturing Group"
    elif kind == "already_solved":
        text = pick(rng, [f"Two years since we automated our bookkeeping and I haven't opened a spreadsheet since. Best decision we made at {shop}.",
                          "Shout out to our bookkeeper, who has our books closed by the 5th every single month. Worth every penny."])
        headline = f"Owner, {shop}"
    elif kind == "recruiter":
        text = pick(rng, ["We're hiring a Controller for a fast-growing client in Austin. Strong close and consolidation experience required.",
                          "Hiring: Senior Accountant, hybrid in Toronto. QuickBooks and month-end experience a must. DM me."])
        headline = "Senior Recruiter, Finance & Accounting"
    else:
        text = pick(rng, [f"Grateful for every customer who walked into {shop} this year. Here's to 2027!",
                          "Three lessons from my first year running a business: hire slowly, answer every review, and take a real day off."])
        headline = f"Owner, {shop}"
    return text, headline, kind, 0


def main():
    rng = np.random.default_rng(SEED)
    rows = []
    for i in range(N_POSTS):
        text, headline, kind, label = buyer(rng) if rng.random() < BUYER_SHARE else noise(rng)
        text += pick(rng, ["", "", "", " Thoughts?", " #smallbusiness", " #accounting", " Curious what others think.",
                           " (Asking for a friend. The friend is me.)", " #founders"])
        rows.append({
            "post_id": f"P{i + 1:03d}",
            "platform": "LinkedIn" if rng.random() < 0.6 else "X",
            "author": f"{pick(rng, FIRST)} {pick(rng, LAST)}",
            "headline": headline,
            "posted": (pd.Timestamp("2026-11-02") + pd.Timedelta(days=int(rng.integers(0, 28)))).date(),
            "text": text,
            "true_signal": kind,
            "true_buyer": label,
        })
    df = pd.DataFrame(rows)
    (ROOT / "data").mkdir(exist_ok=True)
    df.to_csv(ROOT / "data" / "posts.csv", index=False)
    print(f"{len(df)} posts, {df.true_buyer.sum()} from likely buyers")


if __name__ == "__main__":
    main()
