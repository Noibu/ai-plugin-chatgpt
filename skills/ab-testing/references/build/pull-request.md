# The pull request

Read this when the option includes a pull request: the end-to-end run, "Prepare a pull request", or a later "create the pull request".

## Which host

Classify the host from the repository's address: `github.com` or GitHub Enterprise is GitHub; `gitlab.com` or a self-hosted GitLab is GitLab; `bitbucket.org` or Bitbucket Data Center is Bitbucket; `dev.azure.com` or `*.visualstudio.com` is Azure DevOps. Use whichever code-host connection this session has for that host, and read its own documentation for how it creates a branch, commits files and opens a pull request. Never ask which host the code is on when an address says it.

## Opening it

1. **Write only with a connection that can write.** The environment check recorded whether the session can create a branch, commit and open a pull request on this repository. If it can't, go to "When nothing can be pushed".
2. **Branch** from the default branch: `agent/ab-<slug>`, where `<slug>` is the test's title in lower case with hyphens. Reuse the branch when this build already made it.
3. **Commit exactly the files in `build/<key>/changed/`.** Before each one, read the file on the default branch again: if it changed since `original/` was saved, redo that file's edit on the new content and run `make_patch.py` again. Never overwrite someone else's change.
4. **Open the pull request** against the default branch, using the repository's own template when it has one (`.github/pull_request_template.md`, `.gitlab/merge_request_templates/`, `.azuredevops/pull_request_template.md`). Never merge it, never enable auto-merge, and never push to the default branch.
5. **If a write fails on sign-in** (an expired or revoked connection), stop without retrying, keep the files, and follow [run-modes.md](run-modes.md), "When the pick needs a connection".
6. **Record** the branch and the pull request's number and link in `state.json`. The link is the one the host returned.

## What the pull request says

- The test: its id and link in Noibu, flag key, variation names, targeting, success and secondary metrics.
- The evidence, quoted from the test's `evidence` (claim, numbers, source), with correlational evidence labelled.
- A **Design** section when a prototype was confirmed ([draft and code](draft-and-code.md)).
- `fixFirst`, when present.
- A table of the original against variation B.
- The files changed and why (`files.md`).
- **Blast radius:** where each file renders, and that visitors in the original see no change.
- How to see each version ([QA](qa.md), "Seeing variation B").
- **Launch order:** merge, confirm the code is live, then start the test in Noibu. A test started before its code is live counts visitors into a variation they can't see.
- Overlap with running tests, and which older pull request this one replaces.

Evidence numbers are the store's own analytics. They go in the pull request because the repository is the store's; never put customer identifiers or session links there.

## When nothing can be pushed

The session has no code host that can write, the person skipped connecting one, or the source is a Shopify theme that is not in a repository.

- Deliver `ab-<slug>.patch` as a file, with the pull request's title and description as text ready to paste, and the branch name to use.
- Say plainly that no pull request was opened and nothing was pushed.
- For a theme that is not in a repository, say that the change can still be previewed on an unpublished theme, and that going live means publishing it in Shopify, which is the merchant's step.
- The end-to-end run stops at [the hand-off](handoff-and-start.md) here: there is no merge to wait for. It picks up when the person says the change is live.

## Is it merged?

Read the pull request's state through the same connection: merged on GitHub, `merged` on GitLab, `MERGED` on Bitbucket, `completed` on Azure DevOps. When it can't be read, ask the person.

## A preview deployment from the repository's own pipeline

Decide whether the repository posts a preview deployment for each pull request from its configuration files (`.github/workflows/`, `.gitlab-ci.yml`, `bitbucket-pipelines.yml`, `azure-pipelines.yml`, `vercel.json`, `netlify.toml` and similar). Don't guess. When it does, the preview's address is in the pull request's checks or comments a few minutes after it opens: read it from there, wait up to ten minutes, and confirm the preview serves the flag key before testing on it.
