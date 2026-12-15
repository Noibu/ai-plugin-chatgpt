# Connecting the code host (Step 5)

Read only the section for the host the user picked. You do every step yourself. The user's part is limited to clicking Connect or an install suggestion, signing in to the provider's own window, approving an action, and picking from options. Only when a step genuinely can't be automated (named below) do you ask for that one action, in one sentence.

Discover apps by capability, not by a hardcoded tool prefix: the current tool schemas are authoritative. Use ChatGPT's native app/plugin discovery and its install or Connect suggestions to connect a provider; never create a direct MCP connection, ask for tokens, or require Codex or local configuration.

## Proving reads

A host counts as connected only when its proving read succeeds. Run it silently after every connection attempt.

| Host | Proving read |
|---|---|
| GitHub | The app returns the signed-in user (or the repositories it can see), **and** the chosen repo is readable (a read of its root or its default branch). |
| Bitbucket | The app lists a **Bitbucket** workspace and a read of its repositories succeeds. Jira or Confluence access alone doesn't count. |
| Azure DevOps | The app lists the organization's projects, and the chosen repo is readable. |

## Finding the repo without asking

Before asking, look for it: repo URLs in the business context or earlier in the chat, then (once an app works) repo names matching the domain, brand or platform (Shopify theme, BigCommerce Stencil/Cornerstone, storefront/frontend/theme). Ask only when that doesn't settle it, and then as options, not free text.

---

## GitHub

1. **Already connected?** Run the proving read. Passes → done.
2. **Connect.** Use the GitHub install or Connect suggestion from discovery, then the connection check-in with "Connect GitHub and sign in."
   - Confirmed connected but no tools in this chat → "GitHub is connected." Go to SKILL.md Step 5 item 4. The release workflow is added in the browser, so Step 6 can still run.
   - No GitHub app available → record "Connect GitHub to ChatGPT" as a to-do for the user, pick the repo as SKILL.md Step 5 item 4 does for an app that isn't loaded, and go on (Step 6 still runs in the browser).
3. **Repo not visible.** The account connects but the repo isn't readable → ChatGPT's GitHub access hasn't been granted to that repo or organization. Show the app's own Connect/manage action so they can add the repo. An organization that needs an admin to approve → record "Org admin approves ChatGPT's GitHub access to <owner/repo>" as a to-do and continue.
4. Re-run the proving read and confirm in one line ("GitHub connected as <login>, and I can see <owner/repo>.").

---

## Bitbucket (Cloud)

Bitbucket may connect through Bitbucket's own app or Atlassian's. If it's Atlassian's, say so in the same line as the Connect suggestion so the name isn't a surprise. A repo URL that isn't on `bitbucket.org` (Data Center or Server) → say it isn't supported and record a to-do.

1. **Already connected?** Run the proving read. Passes → done.
2. **Connect.** Use the Bitbucket (or Atlassian) install or Connect suggestion, then the connection check-in with "Connect Bitbucket and sign in with your Atlassian account."
   - Confirmed connected but no tools in this chat, or no app available → "Bitbucket is connected." (or record "Connect Bitbucket to ChatGPT" as a to-do) and go to SKILL.md Step 5 item 4. The pipeline is added in the browser, so Step 6 can still run.
3. Re-run the proving read and confirm the workspace and repo in one line.
4. **Proving read fails after a successful sign-in:** Atlassian access but no Bitbucket workspace listed → the workspace isn't linked to their Atlassian organization, or an admin restricts the app: record it for their Atlassian admin.

---

## Azure DevOps

1. **Already connected?** Run the proving read. Passes → done.
2. **Project link.** Find an ADO URL in the business context or the chat first (`dev.azure.com/<org>/<project>/_git/<repo>`, or `<org>.visualstudio.com/...`). Only if none is found, ask one question so they can paste it into the typed-answer field:
   - question: "Paste the link to your Azure DevOps project or repo. It starts with dev.azure.com."
   - options: "I don't have the link" ("Note it and keep going") and "It's not on Azure DevOps" ("Pick a different place")
   - Pasted link → read the organization, project and repo from it (spaces show as `%20`). The organization name is **case-sensitive**: keep its casing. Confirm it back in one line and record it.
   - "I don't have the link" → record "Connect Azure DevOps (needs the project link)" as a to-do, skip Step 6, go to Step 7.
   - "It's not on Azure DevOps" → ask the code-host question again.
3. **Connect.** If discovery returns an Azure DevOps app, show its install or Connect suggestion and run the connection check-in with "Connect Azure DevOps and sign in with your Microsoft account." Then the proving read.
4. **No Azure DevOps app available, or confirmed connected but no tools here:** say "I'll set up Azure DevOps through your browser instead." and carry on: the repo comes from the link, and Step 6 does the file, pull request and pipeline in the browser. No local server installs, desktop config edits or hand-offs to other apps.
5. **Diagnose failures yourself:** projects visible but no repos → their access level is Stakeholder: record "ADO admin changes <user> to Basic" for Step 8. "Not authorized" → wrong Microsoft account: ask them to sign in with the account that has access.
