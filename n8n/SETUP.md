# Run the buying signal agent in n8n

The workflow in this folder does the same job as the Python version, inside n8n:

**Run it** → **Get posts** (reads `data/posts.csv` from this repo) → **Filter posts and build requests** (drops clear non-buyers and writes one request per post) → **Score with Claude** → **Rank likely buyers** (keeps posts scoring 70 or more and writes a digest)

Nothing is sent to anyone. The last step produces a ranked list for a person to review.

## What you need

- An n8n account. The free trial of n8n Cloud works, or a self-hosted copy
- A Claude API key from the Claude Console (Settings, API keys). Add a few dollars of credit first; one full run of the 117 posts that pass the rules costs well under a dollar

## Steps

1. **Add your API key as a credential.** In n8n, open **Credentials**, choose **Create credential**, and pick **Header Auth**. Set **Name** to `x-api-key` and **Value** to your key (it starts with `sk-ant-`). Save it as `Claude API key`
2. **Import the workflow.** Open **Workflows**, choose **Import from file** (or **Import from URL**), and select `n8n/buying_signal_workflow.json` from this repo
3. **Connect the credential.** Open the **Score with Claude** node. Under **Credential for Header Auth**, pick `Claude API key`
4. **Run a small test.** Click **Test workflow**. The **Filter posts and build requests** node only sends the first 20 posts (`LIMIT = 20` at the top of its code), so the first run is quick and cheap
5. **Check the output.** Click the **Rank likely buyers** node. `lead_count` shows how many posts scored 70 or more, `digest` is the readable list, and `leads` holds each lead's score, signal, reason and suggested first line
6. **Run everything.** Change `LIMIT = 20` to `LIMIT = 0` and run it again to score every post that passes the rules

## Make it useful day to day

- **On a schedule:** replace **Run it** with a **Schedule Trigger** (for example, weekdays at 8am)
- **Send the digest somewhere:** after **Rank likely buyers**, add a **Slack** node (post `{{ $json.digest }}` to a channel) or a **Gmail** node (email it to the sales lead)
- **Save leads to a sheet or CRM:** add a **Split Out** node on the `leads` field, then a **Google Sheets** or **HubSpot** node to add one row or contact per lead
- **Use real posts:** swap **Get posts** for an approved source, such as the X API, a Clay table, or an export of Sales Navigator alerts. Don't scrape LinkedIn: its terms forbid it

## If something goes wrong

- **401 from Score with Claude:** the credential name must be exactly `x-api-key`, and the key needs credit on the account
- **429 (too many requests):** the node already sends 5 posts every 2 seconds. Raise **Batch Interval** under the node's options
- **404 model not found:** change `MODEL` at the top of the **Filter posts and build requests** code to a model your account can use
- **Get posts fails:** the repo must be public, or point **Get posts** at your own copy of `posts.csv`
