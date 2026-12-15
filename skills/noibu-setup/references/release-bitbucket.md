# Release reporting: Bitbucket Pipelines (Step 6)

Works on **Bitbucket Cloud** only (bitbucket.org). Data Center and Server have no Pipelines: if that's what they run, say so and record a to-do.

You do every step. The user's part: signing in if the browser isn't (section 0), one click to confirm the details (section 2), the merge and first pipeline run, and turning on 2-step verification if Bitbucket asks for it (an account security setting you never change). Nothing else.

**Where the change is made:** the browser this session controls (connected Chrome or the desktop's built-in browser), signed in to bitbucket.org. Don't use app passwords or API tokens. No browser → SKILL.md Step 6 item 4 (a download for their developer).

## 0. Sign-in, then access (before anything else)

Check in this order, before asking anything. Never judge access while signed out: signed out, a public repo shows "Access level: Read" to everyone.

1. **Signed in?** Open `https://bitbucket.org/account/settings/`. Any signed-in user can open it; signed out, Bitbucket sends you to the Atlassian login → the sign-in check-in ([questions and check-ins](questions.md)). "Skip for now" there records "Add the Noibu release step to <workspace/repo>" for the user. Don't use a repo's `/admin` pages for this: they only open for repo admins.
2. **Write access?** Only once signed in: open `https://bitbucket.org/<workspace>/<repo>` and read the access level it shows. Write or Admin → go on. Read → no write access (Blockers).

## 1. Domain

Use the domain **UUID** from Step 2 (not the `numId`). Only if missing: resolve with `noibu_get_domain` / `noibu_list_domains`, asking which if several.

## 2. Confirm the details (one click)

Defaults: the repo from Step 5; the trigger branch = the default branch (`main` if you can't tell); the component = `frontend` (or what the business context or repo name suggests); a pull request. Then one question:
- Say why first, in one line of chat: "Next, Noibu should know whenever your site gets an update. Then, if errors spike or sales dip, you can see straight away whether an update caused it."
- question: "To turn this on, I'll add one small file to <repo>. It's a one-time change your team can review before it goes in. After that, every update your team ships is logged in Noibu automatically."
- options: "Sounds good" ("Set it up") and "Change something" ("Which branch, the label, or skip the review")
- Keep the words the user reads plain: no "push", "main", "pipeline", "webhook", "release event" or "pull request" in the message or the question. Name the branch only if it isn't the repo's default.

"Change something" → ask only for what they want changed. (If they ask: every update to the branch is logged as a successful release; Noibu doesn't check that the deploy itself succeeded.) If they want deployment-based reporting instead of every push, clarify which deployment pipeline first.

## 3. Build and validate the pipeline

File: `bitbucket-pipelines.yml` at the repo root. A repo has only **one**, so this is often an edit.

- File doesn't exist → create it.
- File exists → keep everything. Add the Noibu step to the pipeline for the selected branch (`pipelines > branches > <branch>`), after any build or deploy steps.
- **Gotcha:** if the file only has a `default` pipeline, a new branch pipeline stops `default` from running on that branch. Copy the `default` steps into the branch pipeline first, then append the Noibu step.
- A Noibu release step already exists → inspect it; don't duplicate it or overwrite unrelated work.

Configure:

- Trigger: push to the selected branch. POST to `https://webhook.noibu.com/release_webhook/<DOMAIN_UUID>`.
- JSON payload (all strings): `component` = the confirmed component; `title` = `"$BITBUCKET_REPO_FULL_NAME release $BITBUCKET_BUILD_NUMBER"`; `description` = the head commit message (`git log -1 --pretty=%B`); `status` = `"success"`; `version` = `$BITBUCKET_COMMIT`; `release_time` = `date -u +%Y-%m-%dT%H:%M:%SZ`.
- Build the JSON with `jq -n --arg ...`; never interpolate the commit message into the JSON string or shell code.
- `curl --fail --max-time 30`. Use an image with git, curl and jq, or install what's missing in the script.
- Script commands as YAML block scalars (`- |`). Name the step "Report release to Noibu".

Validate the YAML with a parser where you can run code, test the script with a commit message full of quotes, backticks and `$( )`, and review the diff. Don't paste the full YAML into chat.

## 4. Make the change in the Bitbucket UI

- Edit via **Source → bitbucket-pipelines.yml → Edit**, or create via **Source → … → Add file**.
- The editor auto-indents typed YAML: insert content in a way that preserves indentation (for example a paste) and check it afterwards.
- Commit message: "Add Noibu release event webhook". PR → tick **Create a pull request for this change**, against the default branch, unmerged. Direct commit only if explicitly chosen.
- Re-read the saved file (raw view of the branch) and confirm it matches the validated YAML exactly.

## 5. Merge, enable Pipelines, verify

1. Share the link in one line ("Here's the one-time change for your team to review: <PR link>"), then ask "Add the one-time Noibu change to <repo> now?" with "Add it now" ("I'll merge it for you") / "My team will review it" ("Merge it when you're ready"). "Add it now" → merge in the browser, subject to repo protections; a required approval you can't give → say who, record it for Step 8, continue with Step 7. "My team will review it" → continue with Step 7; re-check in Step 8.
2. Once merged, open the repo's **Pipelines** page. ("Enable Pipelines" stays greyed out until a valid file is on the default branch; that's expected.)
   - Bitbucket asks for **2-step verification** → "Bitbucket needs 2-step verification on your account before it'll run pipelines. Turn it on in the window I've opened." Then "It's turned on" / "Not now" ("Add it to the to-do list"). Never change it yourself.
   - Then ask "Run it once now to check updates reach Noibu?" ("Yes, run it" / "Not now"). On yes, click **Run initial pipeline** (or **Run pipeline**) for the trigger branch.
   - Not a repo admin and Pipelines can't be enabled → say who needs to do it and record it for Step 8.
3. Watch the run until "Report release to Noibu" finishes. Green → `noibu_list_releases` for the domain UUID shows the component, status success, title `<workspace>/<repo> release <build number>` and the commit SHA; report it in one line. Red → read the step log, diagnose, fix through the same PR flow, re-run.
4. Don't claim delivery unless `noibu_list_releases` shows it. Record the PR link and release state.

## Blockers and fixes

- No browser, no write access, Data Center/Server, or a repository policy blocks the change → stop this step, say what's blocking and who can fix it, record it for Step 8, and move on.

| Symptom | Likely cause | What you do |
|---|---|---|
| "Enable Pipelines" greyed out | No valid file on the default branch yet | Get the PR merged, check again |
| Run never starts | File not on the trigger branch, or initial pipeline not run | Confirm the merge, run the initial pipeline |
| Other pipelines stopped on that branch | A branch pipeline replaced `default` | Copy the `default` steps into the branch pipeline |
| HTTP error in the step | Wrong domain UUID or URL | Fix the UUID and URL |
| Messy indentation | Editor auto-indented typed text | Re-insert by pasting and re-verify |
