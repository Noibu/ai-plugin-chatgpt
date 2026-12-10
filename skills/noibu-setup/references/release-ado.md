# Release reporting: Azure Pipelines (Step 6)

You do every step. The user's part: signing in if the browser isn't (section 0), one click to confirm the details (section 2), and the merge and first pipeline run. Nothing else.

**Where the change is made.** Use a connected Azure DevOps app for repo work (read files, branch, commit, PR) when it has those actions; use the browser this session controls (connected Chrome or the desktop's built-in browser) for everything else, and for all of it when there's no app. Neither → SKILL.md Step 6 item 4 (a download for their developer). Prerequisites to check yourself: the repo has at least one commit and a default branch; the user can create pipelines; the organization has Microsoft-hosted pipeline parallelism.

## 0. Sign-in, then access (before anything else)

1. **Signed in to dev.azure.com in the browser?** Open `https://dev.azure.com/<org>`. Signed in → their organization opens. Signed out → Microsoft sign-in → the sign-in check-in ([questions and check-ins](questions.md)). "Skip for now" there records "Add the Noibu release pipeline to <repo>" for the user.
2. **Write access?** The first write (creating the branch in section 4) is the access check: a permission error there → no write access (Blockers). Never judge access from a signed-out page.

## 1. Domain

Use the domain **UUID** from Step 2 (not the `numId`). Only if missing: resolve with `noibu_get_domain` / `noibu_list_domains`, asking which if several.

## 2. Confirm the details (one click)

Defaults: the repo from Step 5; the trigger branch = the default branch (`main` if you can't tell); the component = `frontend` (or what the business context or repo name suggests); a pull request. Then one question:
- Say why first, in one line of chat: "Next, Noibu should know whenever your site gets an update. Then, if errors spike or sales dip, you can see straight away whether an update caused it."
- question: "To turn this on, I'll add one small file to <repo>. It's a one-time change your team can review before it goes in. After that, every update your team ships is logged in Noibu automatically."
- options: "Sounds good" ("Set it up") and "Change something" ("Which branch, the label, or skip the review")
- Keep the words the user reads plain: no "push", "main", "pipeline", "webhook", "release event" or "pull request" in the message or the question. Name the branch only if it isn't the repo's default.

(If they ask: every update to the branch is logged as a successful release; Noibu doesn't check that the deploy itself succeeded.) If, under "Change something", they want deployment-based reporting, ask which pipeline and stage, place the webhook step after the final deployment stage, and also report status `"failed"` when the deployment fails.

## 3. Build and validate the YAML

File: `noibu-release.yml` at the repo root (follow the repo's pipeline-file convention if it has one).

- Trigger: push to the selected branch only; `pr: none`. Pool: `vmImage: ubuntu-latest`.
- One bash step, "Report release to Noibu", POSTing to `https://webhook.noibu.com/release_webhook/<DOMAIN_UUID>` with `Content-Type: application/json`.
- Payload: `component` = the confirmed component; `title` = `"$BUILD_REPOSITORY_NAME release $BUILD_BUILDNUMBER"`; `description` = `$BUILD_SOURCEVERSIONMESSAGE`; `status` = `"success"`; `version` = `$BUILD_SOURCEVERSION`; `release_time` = `date -u +%Y-%m-%dT%H:%M:%SZ`.
- Build the JSON with `jq -n --arg ...`. Read the commit message **only through the environment variable**: never `$(Build.SourceVersionMessage)` macro syntax in the script body (Azure substitutes it into the script text, so a crafted commit message could inject shell code).
- `curl --fail --silent --show-error --max-time 30`.
- Check existing pipeline YAML first; don't duplicate reporting or overwrite unrelated work.

Validate the YAML with a parser where you can run code, and review the diff. Don't paste the full YAML into chat.

## 4. Commit

- With the app, or in the browser (**Repos → Files → New → File**, keeping indentation exactly, then commit to a new branch with **Create a pull request** ticked).
- Commit message: "Add Noibu release event webhook". PR → new branch, against the default branch, unmerged. Direct commit only if explicitly chosen.
- Re-read the saved file and confirm it matches the validated YAML exactly.

## 5. Merge, register the pipeline, verify

1. Share the link in one line ("Here's the one-time change for your team to review: <PR link>"), then ask "Add the one-time Noibu change to <repo> now?" with "Add it now" ("I'll merge it for you") / "My team will review it" ("Merge it when you're ready"). "Add it now" → complete the PR, subject to branch policies; a required reviewer you can't stand in for → say who, record it for Step 8, continue with Step 7. "My team will review it" → continue with Step 7; re-check in Step 8.
2. Once the file is on the trigger branch, **register the pipeline**: Azure DevOps doesn't run a YAML file until a pipeline points at it. Check for an existing one first. Create it with the app if it can; otherwise in the browser: **Pipelines → New pipeline → Azure Repos Git →** the repo **→ Existing Azure Pipelines YAML file →** trigger branch and `/noibu-release.yml` **→ Save**.
3. Ask "Run it once now to check updates reach Noibu?" ("Yes, run it" / "Not now"). On yes, run it and watch until "Report release to Noibu" finishes. Green → `noibu_list_releases` for the domain UUID shows the component, status success, title `<repo> release <build number>` and the commit SHA; report it in one line. Red → read the log, diagnose, fix through the same PR flow, re-run.
4. Don't claim delivery unless `noibu_list_releases` shows it. Record the PR, pipeline link and release state.

## Blockers and fixes

- No write or pipeline-creation permission, branch policies, or an empty repo → stop this step, say what's blocking and who can fix it, record it for Step 8, and move on.

| Symptom | Likely cause | What you do |
|---|---|---|
| Run never starts | Pipeline not registered, or file not on the trigger branch | Confirm the merge, register the pipeline |
| Run stays queued / parallelism error | No Microsoft-hosted parallelism | Record "ADO admin requests a free parallelism grant or buys a parallel job" for Step 8 |
| HTTP error in the step | Wrong domain UUID or URL | Fix the UUID and URL |
