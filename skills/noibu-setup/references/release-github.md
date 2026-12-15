# Release reporting: GitHub Actions (Step 6)

You do every step. The user's part: signing in if the browser isn't (section 0), one click to confirm the details (section 2), and the merge. Nothing else.

**Where the change is made.** Prefer the browser this session controls (connected Chrome or the desktop's built-in browser), signed in to the user's GitHub: GitHub apps usually can't create workflow files. Use the GitHub app's write tools only if it exposes file-create and pull-request actions; if a write fails on permissions (workflow files need extra access), switch to the browser. Neither available → SKILL.md Step 6 item 4 (a download for their developer).

## 0. Sign-in, then access (before anything else)

Check in this order, before asking anything. Never judge access while signed out: a signed-out visitor can still view a public repo, so everyone looks read-only.

1. **Signed in?** Open `https://github.com/settings/profile`. Any signed-in user can open it; signed out, GitHub sends you to its login page → the sign-in check-in ([questions and check-ins](questions.md)). "Skip for now" there records "Add the Noibu release workflow to <owner/repo>" for the user.
2. **Write access?** Only once signed in: open `https://github.com/<owner/repo>/new/<default branch>`. The new-file editor opens → write access; it's also the page section 3 uses. "You need to fork this repository", or a 404 on a private repo → no write access (Blockers).

## 1. Domain

Use the domain **UUID** from Step 2 (not the `numId`). Only if missing: resolve it with `noibu_get_domain` / `noibu_list_domains`, asking which if several. Never ask the user to look it up.

## 2. Confirm the details (one click)

Work out defaults instead of asking: the repo from Step 5; the trigger branch = the repo's default branch (`main` if you can't tell); the component = `frontend` (or what the business context or repo name suggests, e.g. `checkout`); a pull request. Then one question:
- Say why first, in one line of chat: "Next, Noibu should know whenever your site gets an update. Then, if errors spike or sales dip, you can see straight away whether an update caused it."
- question: "To turn this on, I'll add one small file to <repo>. It's a one-time change your team can review before it goes in. After that, every update your team ships is logged in Noibu automatically."
- options: "Sounds good" ("Set it up") and "Change something" ("Which branch, the label, or skip the review")
- Keep the words the user reads plain: no "push", "main", "pipeline", "webhook", "release event" or "pull request" in the message or the question. Name the branch only if it isn't the repo's default.

"Sounds good" → go ahead with no more questions. "Change something" → ask only for what they want changed, in one message, then go ahead. (If they ask: every update to the branch is logged as a successful release; Noibu doesn't check that the deploy itself succeeded.)

## 3. Add the workflow

- First check `.github/workflows/` for an existing Noibu workflow (any file mentioning `webhook.noibu.com`). If one exists, read it and don't add a duplicate; fix it only if it's broken, and say what you changed.
- File: `.github/workflows/noibu-release.yml`. Commit message: "Add Noibu release event webhook".
- PR → commit to a new branch (`noibu/release-events`) and open the PR against the default branch, unmerged. Direct commit only when they explicitly chose it.
- **In the browser:** create the file from the new-file page. GitHub's editor auto-indents typed YAML, so insert the content in a way that keeps indentation exactly (for example a paste). Choose **Create a new branch and start a pull request**, then open the PR.
- **After saving, re-read the file (raw view of the branch)** and confirm it matches what you validated exactly.

## 4. Workflow content

Payload: title `"<repo> release <run number>"`; description = the head commit message followed by `"— by <commit author name>"` (fall back to `github.actor`); status `"success"`; version = the commit SHA; release_time = now in UTC (RFC3339). Build the JSON with `jq`, pass commit text through **environment variables** (never `${{ }}` straight into the shell script), fail on HTTP errors, and set a timeout.

Template (fill in the branch, component and domain UUID):

```yaml
name: Noibu release event

on:
  push:
    branches: [main]

jobs:
  report-release:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    steps:
      - name: Report release to Noibu
        env:
          NOIBU_URL: https://webhook.noibu.com/release_webhook/<DOMAIN_UUID>
          COMPONENT: frontend
          REPO_NAME: ${{ github.event.repository.name }}
          RUN_NUMBER: ${{ github.run_number }}
          COMMIT_MESSAGE: ${{ github.event.head_commit.message }}
          COMMIT_AUTHOR: ${{ github.event.head_commit.author.name }}
          ACTOR: ${{ github.actor }}
          COMMIT_SHA: ${{ github.sha }}
        run: |
          author="${COMMIT_AUTHOR:-$ACTOR}"
          payload=$(jq -n \
            --arg component "$COMPONENT" \
            --arg title "$REPO_NAME release $RUN_NUMBER" \
            --arg description "$COMMIT_MESSAGE — by $author" \
            --arg version "$COMMIT_SHA" \
            --arg release_time "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
            '{component: $component, title: $title, description: $description, status: "success", version: $version, release_time: $release_time}')
          curl --fail --silent --show-error --max-time 30 \
            -H "Content-Type: application/json" \
            -d "$payload" \
            "$NOIBU_URL"
```

Before inserting it, validate the YAML with a parser where you can run code, and run the script against a commit message full of quotes, backticks and `$( )` to confirm it stays inert. Don't paste the whole YAML into chat.

## 5. Merge and verify

1. Share the link in one line ("Here's the one-time change for your team to review: <PR link>"), then ask: "Add the one-time Noibu change to <repo> now?" with "Add it now" ("I'll merge it for you") / "My team will review it" ("Merge it when you're ready").
   - **Add it now** → merge in the browser (or with the app, if it can), subject to branch protection. A required review you can't give → say who needs to approve, record it for Step 8, and continue with Step 7.
   - **My team will review it** → continue with Step 7; re-check the PR in Step 8.
   - **Direct commit** was chosen → nothing to merge.
2. Once merged, the merge push is the first release. Watch the "Noibu release event" run on the repo's **Actions** page (or the app's workflow-run reads) until it finishes.
   - Green → call `noibu_list_releases` for the domain UUID and confirm an entry with the component, status success, title `<repo> release <run number>` and the commit SHA as version. Report it in one line.
   - Red → open the run log, diagnose (wrong domain UUID or URL, YAML indentation, missing `jq`), fix it with a follow-up commit through the same PR flow, and re-run.
3. Don't claim delivery unless `noibu_list_releases` shows it. Record the PR link and release state in the ledger.

## Blockers

- Not signed in → section 0's sign-in check-in. Never type credentials.
- No browser this session can control and no write-capable GitHub app → SKILL.md Step 6 item 4.
- No write access, or branch protection blocks the change → stop this step, say exactly what's blocking and who can fix it, record it for Step 8, and move on. Don't work around protections.
