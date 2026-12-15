---
name: noibu-setup
description: "Set up Noibu in ChatGPT, step by step: connect Noibu and your store, schedule your recurring reports, connect your code, log your site updates in Noibu, and add your business context. Use to get started with Noibu or to finish a setup you started earlier."
---

# Set up Noibu

Walk a new customer from "plugin installed" to "ChatGPT is connected to Noibu, their store and their code, and is sending them scheduled reports". The setup is a guided checklist of nine steps. Each step checks what is already in place first and only asks the user to act on what's missing, so running it again later picks up where they left off.

Read [shared query guidance](../querying-noibu-data/SKILL.md) and [runtime guidance](../querying-noibu-data/references/chatgpt-runtime.md) first. On every `noibu_*` call this setup makes, pass `skill: "noibu-setup"`, a short `skillStep` (for example `"step2-resolve-domain"`), `skillVersion: "1.1.0"` and a one-line `rationale`.

## Ground rules

- **Talk like a person.** These files are instructions for you. Never quote, name or link them, their rule text or skill names. Say what is happening, what is missing and what the user can do about it.
- **You do the work; the user approves and picks.** Every step is carried out by you with the tools this session actually has (Noibu, connected apps, the scheduler, the browser, file creation). The user's part is limited to: clicking Connect or an install suggestion, signing in or approving in a provider's own window, approving a tool action, clicking a link you give them, and choosing from options. Never hand them instructions, menu paths, or help-centre links to follow. When something can't be automated (a sign-in, creating a project, an account security setting), ask for that single action in one sentence and continue as soon as they're back.
- **Interactive only.** This setup needs a person in the chat. On a scheduled or unattended run, say "Noibu setup needs you in the chat, so this run did nothing." and stop.
- **One step at a time.** Open each step with a one-line header (`**Step 3 of 9 · Connect Shopify**`), do it, and close it with one line of result before moving on. Don't front-load all nine steps' questions.
- **Check before asking.** Every step starts by checking whether it's already done (tool available, read succeeds, task exists). Already done → say so in one line and move on.
- **Skippable.** The user can skip any step from Step 3 on ("skip", "later", "not now"). Record it as skipped with who needs to do it, and carry it into Step 8.
- **Nothing is a dead end.** When a step can't be finished (an unsupported host, a missing permission, an admin who has to approve), record it as a to-do with who needs to do it and move on. Step 8 lists every to-do.
- **Keep a ledger.** Hold these facts in the conversation as you learn them and reuse them; never re-ask: company name, domain name, domain UUID (`id`), domain `numId`, platform, Shopify shop, theme-change path (Shopify app / Noibu theme tools / none), report timezone and scheduled tasks, code host, Azure DevOps organization, repo, trigger branch, component name, release PR or pipeline link, business context (saved / file name / skipped), project status, skipped steps, and every to-do with its owner.
- **Every choice is one click.** Ask choices with the native question tool, with a typed-answer fallback ([questions and check-ins](references/questions.md)).
- **Connecting something is one click too.** After every Connect or install suggestion, use the connection check-in ([questions and check-ins](references/questions.md)): the user confirms it's connected and you carry on, with no polling and no "check again" loops.
- **The setup stays in this one chat.** If an app the user just connected doesn't show its tools here, it's still connected: later chats and scheduled tasks get it. Each step has a path that works without its tools; take it and keep going. The one exception is Noibu itself (Step 1).
- **Never type secrets.** Don't enter passwords, API tokens or one-time codes, and never ask for a token in the chat. Sign-ins happen in the provider's own window.
- **Don't change their store, settings or security.** Store changes, merging PRs, enabling 2-step verification, turning on pipelines and changing ChatGPT permission or security settings are the user's to do. Repo changes happen only through a pull request (unless they explicitly pick a direct commit) and only after the Step 6 confirmation.
- **Setup doesn't run reports.** No analytics, scans, A/B drafts or fixes during setup; the only scheduled tasks it creates are Step 4's.

---

## Step 1 · Connect Noibu

Runs before anything else. Installing the plugin usually connects Noibu already, so this is normally a one-line check.

- **Check:** discover the Noibu tools through this plugin's connection and call `noibu_get_current_user`. It succeeds → say "Noibu is connected." and go to Step 2. Don't show identity fields beyond the user's name.
- **Not connected (no tools, or authentication required):** say in two sentences that you'll get them fully set up (Noibu, their store, their code, release tracking and scheduled reports) and that the first thing is connecting Noibu. Then point them to the plugin's own **Connect** action and the Noibu sign-in, and run the connection check-in ([questions and check-ins](references/questions.md)) with no "Skip" option. Never create a second direct-URL connection, never ask for pasted credentials or local configuration, and never mention other Noibu servers.
  - Tools come back and `noibu_get_current_user` succeeds → continue to Step 2.
  - Confirmed connected but the tools still aren't in this chat → this is the one place the setup moves to a fresh chat, because every later step needs Noibu. Say "Noibu is connected. Let's pick up your setup in a new chat so I can use it. Start a new chat and send:" followed by a code block containing exactly `Continue my Noibu setup.` Stop here.
  - Any other reply → answer briefly and ask again.

## Step 2 · Confirm the domain

Every question in this step uses the question pop-up ([questions and check-ins](references/questions.md)), never a plain-text question in chat.

1. If the user named a domain or UUID, use it (`noibu_get_domain` for a name; on a miss, `noibu_list_domains`). Otherwise call `noibu_list_domains` with `pagination: {limit: 50, offset: 0}`, continuing pagination as needed. Empty results usually mean the account has no domain access yet, not a broken connection: say so, and that a Noibu admin on their team can add them in console.noibu.com; stop there.
2. **They named it and it resolved:** say "Setting up <domain>." in one line, with no confirmation question.
3. **One domain:** ask "Is <domain> the store we're setting up?" with "Yes, that's it" / "No, it's a different site".
4. **A few domains (up to 10):** pick the most likely one (the most recent traffic if the list shows it, else the first production-looking one, not a checkout or staging domain) and ask "Which store are we setting up?" with it first, up to two other likely domains, and "A different site". The pop-up's typed-answer field takes any other name.
5. **Many domains (more than 10, for example an agency or Noibu staff account):** don't guess and don't list them. Ask "Which store are we setting up? Type its URL in the box below." with up to three domains that belong to the user's own company (if the list shows which those are) plus "Show me my stores" (lists up to 20 domain names in chat, then the same question again). Resolve the typed answer with `noibu_get_domain`.
6. **"No" / "A different site":** ask for the site's URL or name in the pop-up's typed-answer field, resolve it with `noibu_get_domain`, and confirm once more. Not in their Noibu account → say they need access to it in console.noibu.com (a Noibu admin on their team can add them) and stop.
7. Record the domain name, its **UUID** (`id`) and integer **`numId`**. Analytics, releases and context reads use the UUID; saving business context and the Noibu theme tools use the `numId`.
8. Call `noibu_get_company` once, record the company name, and mention any sibling domains (a separate checkout domain is common) in one line. The rest of the setup is for the confirmed domain.

## Step 3 · Connect the store platform (Shopify)

1. **Identify the platform.** Use the first signal that settles it: the platform from `noibu_get_domain`; the live storefront (`window.Shopify`, `cdn.shopify.com` assets) through the browser or a page fetch; the business context if Noibu has one. Still unclear → ask "Which platform is <domain> built on?" with "Shopify", "BigCommerce", "Salesforce Commerce Cloud", "Something else".
2. **Not Shopify** (or headless with no Shopify theme): say "<domain> runs on <platform>, so there's no store connection to set up." and go to Step 4.
3. **Shopify, already connected?** Discover a connected Shopify store app (tools that read the shop's info or run Admin GraphQL queries). Found → read the shop and compare its domains to the Noibu domain. Match → "Shopify is connected to <shop>." and go to item 5. A different shop → say which one and ask them to switch or sign in with the right store.
4. **Shopify, not connected.** Always offer to connect it before falling back to Noibu's theme tools: never skip from item 3 to item 6.
   - Say why in one line: "Connecting Shopify lets me read your store and make theme changes for you, which you preview before anything goes live."
   - Find **Shopify's official plugin** (developer: Shopify) with the native plugin discovery and show its install or Connect suggestion. It's the one to use even though it also includes developer tools; don't pick a third-party Shopify plugin or a shopping app.
   - Discovery doesn't return it → give the link instead: "[Install the Shopify plugin](https://chatgpt.com/plugins/shopify) and sign in with the account that owns <domain>." Shopify may also ask them to approve access in their Shopify admin.
   - Then the connection check-in ([questions and check-ins](references/questions.md)) with "Install Shopify and sign in with the account that owns <domain>."
   - Tools come back → re-check as in item 3.
   - Confirmed connected but no tools in this chat → theme-change path = **Shopify app** (its theme access is checked the first time a theme change is made); say "Shopify is connected." and finish the step.
   - "Skip for now" → record "Connect Shopify" as a to-do for the user and go to item 6.
5. **Theme changes through the Shopify app (primary).** Check read-only whether it can write theme files: the app's access scopes include `write_themes` and its schema has the `themeFilesUpsert` mutation → theme-change path = **Shopify app**; finish the step. Read-only scopes, or the app can't tell you → keep it for store data and go to item 6.
6. **Noibu theme tools (backup).** Call `noibu_list_store_themes` with the `numId`:
   - Lists themes → theme-change path = **Noibu theme tools**: "Theme changes will go through Noibu (live theme: <name>): I edit a copy of the live theme and give you a preview link, and you publish it in Shopify." 18 or more themes → add that Shopify allows 20 and each preview adds one.
   - Fails or returns nothing → theme-change path = **none**. Say it plainly, for example "Shopify isn't connected yet, so I can't make theme changes for you. Once it's connected (or your Noibu contact enables theme access in Noibu), I can." Record the to-do: "Connect Shopify" for the user if they skipped it, otherwise "Enable Noibu theme access" for their Noibu contact.
7. **Read only.** Nothing in this step changes the store: no theme edits, previews, product or setting changes, or mutations.

## Step 4 · Schedule the recurring reports

The reports run on their own from here on, so set them up early. They don't wait for the business context: each run reads the context saved in Noibu at that moment, so context added later is picked up automatically.

1. **Scheduler available?** Discover ChatGPT's native scheduled-task tool and its task lookup. None → record "Schedule the recurring Noibu reports" as a to-do for the user and go to Step 5.
2. **Already scheduled?** Before explaining anything, list existing tasks and match them by workflow and domain (not only by title).
   - All six exist → "Your Noibu reports are already scheduled (<which run when>), so we're moving on." Go to Step 5, with no explanation or question.
   - Some exist → explain and ask only about the missing ones, and name the existing ones in the confirmation. Never create a duplicate; preserve a paused task's state.
3. **Explain, then ask.** The user hasn't heard of these reports yet, so before creating anything, say in plain words what they get and why. Send this as one short message (fill in the timezone; say "Mondays" and "every day", no skill names):

   > Next, I'll schedule your Noibu reports, so Noibu's findings come to you without you having to ask. They show up here in ChatGPT, and all times are <timezone>.
   > - **Store pulse** (every day, 9 AM): a quick read on how your store did yesterday.
   > - **Checkout** (Mondays, 9 AM): where shoppers drop out of checkout, and why.
   > - **Products** (Mondays, 9 AM): products that get looked at but don't sell.
   > - **Shoppers** (Mondays, 9 AM): which channels, devices and countries buy the most and the least.
   > - **Site health** (Mondays, 9 AM): errors and slow pages that cost you sales, and how to fix them.
   > - **A/B test ideas** (Mondays, 10 AM): the tests most likely to lift sales, from your own data.

   Use the timezone the session reports; if it reports none, end the question with "What city are you in, so they run at your local time?" Then one question, "Set up these six reports at these times?", options "Set them all up" ("I'll create all six"), "Only the daily store pulse" ("Just the 9 AM daily report"), "Skip for now" ("Add it to the to-do list"). A different time typed in (e.g. "8 AM") → use it for every report (A/B test ideas an hour later). Any other typed answer (e.g. which reports) → schedule just those. "Skip for now" → record "Schedule the recurring Noibu reports" as a to-do for the user and go to Step 5.
4. **Create one task per report**, delivered in ChatGPT only (no email, Slack or Notion unless the user asks; that goes through the [connected delivery](../querying-noibu-data/references/scheduling-delivery.md) flow), with the Noibu connection bound through the scheduler's supported controls:

   | Report | When | Task title |
   |---|---|---|
   | Checkout analysis | Mondays 9:00 | `Noibu checkout analysis · <domain>` |
   | Product analysis | Mondays 9:00 | `Noibu product analysis · <domain>` |
   | Segment analysis | Mondays 9:00 | `Noibu segment analysis · <domain>` |
   | Technical diagnosis | Mondays 9:00 | `Noibu tech scan · <domain>` |
   | Store pulse | Daily 9:00 | `Noibu store pulse · <domain>` |
   | A/B test opportunities | Mondays 10:00 | `Noibu A/B test ideas · <domain>` |

   Task prompt (fill the brackets; scheduled runs start cold, so bake in every value):

   > Use the Noibu plugin to run the [report] for [domain] (domain UUID [uuid]) as a scheduled, unattended run, comparing the latest period with the one before it. First call `noibu_get_business_context` with that UUID and use it to judge what matters for this business; if it's empty, carry on without it. Put the report in this task's ChatGPT output only: no email, Slack or Notion delivery, no questions, and no writes (no A/B drafts, PRs, tickets, issue changes, context saves or Site writes).

   For A/B test opportunities, add "Cover all goals and use analytics-only validation unless a browser is available."
5. **Exact times.** Schedule each report at exactly the time in the table (or the time they chose), in their timezone: don't move it a few minutes earlier and don't use the current time. After creating them, read the saved schedules back; any that differ → fix them with the scheduler's update.
6. **Confirm** in one line from the scheduler's results which reports run when (the real saved times). A task the scheduler refused (for example a task limit) → say which and record it as a to-do for the user. Don't claim a report ran; only that the task is saved.

## Step 5 · Connect the codebase

Read [connecting the code host](references/connect-codebase.md) for the host the user picks.

1. **Detect what's already connected.** Discover connected GitHub, Bitbucket (or Atlassian) and Azure DevOps apps and run each one's proving read.
2. **Pick the host.**
   - Exactly one host is connected and proven → name it in one line ("GitHub is already connected as <login>.") and use it; the user can correct it.
   - Otherwise ask the code-host question ([questions and check-ins](references/questions.md)).
3. **Connect the one they pick, straight away,** by running its section end to end. Don't describe the steps first; do them, stopping only for the clicks and approvals named there.
4. **Pick the repo.** If the business context or a URL earlier in the chat identifies it, confirm it in one line. Otherwise search or list what the app can see and ask which repo holds the storefront code for <domain> (up to three likely repos plus a typed answer). App confirmed connected but no tools in this chat → ask the same question with likely names from the business context, and the typed answer for `owner/name` (Bitbucket: `workspace/repo`). Record it.
5. **"Skip"** (no repo, they don't know, or later). Connecting code is optional: say in one line "No problem: your Noibu reports work without it, and you can connect your code any time." Shopify store whose theme path from Step 3 isn't none → add "Theme changes go through Shopify." (or "…through Noibu."). Record the code host and release reporting as **skipped (optional)**, not as to-dos, skip Step 6 and go to Step 7.
6. **Something else typed in** (GitLab, self-hosted, an agency holds the code): check the business context once more; if it names a supported host, confirm in one line and go to item 3. Otherwise say this setup can't connect that host yet, record "Connect the code host (<what they said>)" as a to-do with its owner (their developer or agency), skip Step 6 and go to Step 7.

## Step 6 · Set up release event reporting

Release events tell Noibu when code shipped, so errors and conversion changes can be lined up against deploys. Set this up on the host from Step 5 (Step 5 ended with the code host skipped or as a to-do → skip this step).

1. **Already set up?** Look for an existing Noibu release step in the repo (`.github/workflows/*`, `bitbucket-pipelines.yml` or an Azure pipeline YAML mentioning `webhook.noibu.com`) and call `noibu_list_releases` for the domain UUID. A workflow exists and releases are arriving → say so in one line and go to Step 7.
2. **Run the host's reference end to end yourself**, and only that one: [GitHub](references/release-github.md), [Bitbucket](references/release-bitbucket.md), [Azure DevOps](references/release-ado.md). The user signs in to the host in the browser if needed (checked first, before access), confirms the proposed details with one click, and approves the merge and first run; you write the file, open the PR, register or enable the pipeline, run it and confirm the release reached Noibu.
3. Reuse the domain (Step 2) and repo (Step 5) from the ledger. Branch, component and PR are proposed as defaults and confirmed with one click.
4. **No way to make the change here** (no write-capable app and no browser this session can control): create the filled-in release file as a download, tell them in one line where it goes in the repo, and record "Add the Noibu release file to <repo>" as a to-do for their developer.
5. Record the PR or pipeline link, whether a release has reached Noibu, and anything waiting on someone else (a reviewer, an admin) for Step 8.

## Step 7 · Business context and the Noibu project

The business context keeps every Noibu report and chat grounded in how this business works. The scheduled reports read it from Noibu (per domain), not from a file or a project, so saving it to Noibu is what matters. The ChatGPT project is where it lives for the user's own Noibu chats.

**1. The business context.**
1. **Look first.** Call `noibu_get_business_context` with the domain UUID and check for a context file attached to this chat.
2. **Ask** one question: "Did Noibu give you a business context file for <domain>?" options:
   - "Yes, I have the file" ("Attach it and I'll save it to Noibu")
   - "No, I don't have one" ("Build one with me now; it takes a while")
   - "Skip for now" ("Add it later; your reports still run without it")
   If Noibu already has one or a file is attached, say so in the question ("Noibu already has a business context for <domain>, saved <date>") and put "Use that one" first.
3. **"Yes, I have the file" / "Use that one":** if it isn't attached yet, ask them to attach it. Read it and confirm it's for this domain (name or sentinel UUID). If Noibu has no context for the domain, save it without asking again (choosing this option is the approval): `noibu_insert_business_context` with `domainNumId: numId` and the file's full contents unchanged, then confirm with `noibu_get_business_context` and say "Saved your business context to Noibu." If Noibu already has one (usually saved by their Noibu team), keep it; don't overwrite it.
4. **"No, I don't have one":** run the business-context workflow from this plugin now for this domain (pass the domain, UUID and `numId` from the ledger). It researches, interviews, drafts, and saves to Noibu after the user approves. Come back here when it's done and record where the draft lives (a downloaded file or a Page).
5. **"Skip for now":** "No problem: your reports run without it, and they'll pick it up as soon as it's saved in Noibu." Record "Add the business context (your Noibu contact can provide one)" as a to-do for the user.

**2. The ChatGPT project.**
- If a tool to create a ChatGPT project is available, create `Noibu x <Company>` and add the business context file to its files.
- Otherwise ask in one line: "Create a project called **Noibu x <Company>** and add the business context file you attached to its files." Built in step 4 → name the file to download and add. Skipped → "…you can add your business context file to it later." Then one question with "It's created" / "Later" ("Add it to the to-do list").
- Either way, suggest sharing the project with their team if their workspace allows it, so everyone's chats use the same context.

## Step 8 · Check everything

Re-check each item live (don't rely on what an earlier step said) and report one line each, with ✅, ⚠️ (works but something's pending) or ❌. An app confirmed connected but not loaded in this chat counts as ✅ "connected"; don't re-check it.

- **Noibu:** a `noibu_*` call succeeds.
- **Shopify** (Shopify domains only): the app reads the matching shop, or connected, or no Shopify app available.
- **Theme changes** (Shopify domains only), by Step 3's path: Shopify app → ✅ "Theme changes go through Shopify." (don't check or mention Noibu's backup tools); Noibu theme tools → ✅ if `noibu_list_store_themes` lists themes; none → ⚠️ with the Noibu-contact to-do.
- **Recurring reports:** Step 4's tasks exist with the right titles, times and timezone.
- **Code host:** the proving read passes and the repo is visible, or connected with the repo they named, or the to-do; or "skipped (optional)" with no ⚠️.
- **Release reporting:** the PR or pipeline link, its state (open / merged / registered), and whether `noibu_list_releases` shows a release yet; or the to-do; or "skipped (optional)" with no ⚠️ when the code host was skipped.
- **Business context saved in Noibu:** `noibu_get_business_context` returns non-empty content; skipped or nothing saved → ⚠️ with the to-do.
- **Noibu project:** created, or the to-do.

Then list **anything not done yet**, each with **who needs to do it** (the user, their developer or agency, a code-host admin, a Shopify store owner, or their Noibu contact). Nothing left → "Everything is in place."

## Step 9 · Wrap up

Confirm the setup in two or three lines: what's connected, what's pending and with whom, when the reports run, and where the business context lives (Noibu and the `Noibu x <Company>` project), or that it's still to come. Then give this tip once, as a tip rather than a step: "So Noibu links open in your normal browser, where you're signed in to the Noibu console, go to ChatGPT **Settings → Browser** and set **Web URL and link open destination** and **Local URL open destination** to **Default browser**." You can't read or change those settings, so never say they're set or ask the user to confirm. That's the end of the setup.

## Optional capabilities (when the user asks)

Use the [runtime guidance](../querying-noibu-data/references/chatgpt-runtime.md) and confirm only verified capabilities. Mention these only when relevant; never block setup on them.

- Browser access is optional for analytics. Installation alone is not usable control.
- Accessibility audits follow the [execution prerequisites](../accessibility-audit/references/execution-and-review.md): connected Chrome with the official extension, organization-permitted debugging and site approval. Otherwise offer a clearly labelled limited review.
- **Save as Live Site** uses [persistent dashboards](../querying-noibu-data/references/connected-dashboard.md) and the [permission preflight](../querying-noibu-data/references/site-permissions.md).
- Fixes need connected source: the Shopify theme through Noibu, or a code host with a recognized repository and branch ([source access](../querying-noibu-data/references/source-access.md)). Steps 3 and 5 set this up.
