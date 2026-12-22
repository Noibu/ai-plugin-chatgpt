# ChatGPT runtime adapter

Load this shared reference for outputs, browser work, exports, scheduling, and optional external actions. These instructions supersede inherited presentation and integration assumptions in the data references.

## Connection and skill resources

Use this plugin's Noibu connection and native Connect/sign-in flow. The verified service endpoint is https://mcp.noibu.com/mcp; app-backed releases retain their registered connection rather than creating a second direct-URL MCP server. No CLI or Codex installation is required. An expired token needs native reconnection, not pasted credentials. Resolve resources relative to the packaged skill directory. If a reference cannot be loaded, use the current tool schema and this guide; do not claim it was read.

## Output

Full reports use [native presentation](presentation.md) for KPI/funnel/priority boards and supported conversation action buttons, built and shown by the steps in [build the report](build-report.md). This holds in ChatGPT and in Codex, for every model and effort level. Fall back to prose and tables only as that reference says, after a step was tried and failed. No Claude widgets, slash commands, task lists, connector UUIDs, or Cowork artifacts are required. A follow-up such as "investigate this signal" uses prior evidence and retrieves only new depth. A button sends a user-approved request to ChatGPT; successful host submission is not proof the backend action completed.

A saved report is a timestamped snapshot. **Save as Live Site** publishes that report into a private Site with D1-backed snapshot/history persistence through [the Sites workflow](connected-dashboard.md); it does not imply a live data feed, visitor Noibu consent, or a schedule. Show data timestamps and freshness honestly. Scheduled source reads, totals checks and persisted updates are a separately requested, verified capability. Visitor-connected Noibu reads/Refresh remain an explicit optional mode, not a publication prerequisite. Do not label a local file/Page a published Site. An optional MCP App UI requires actual tool/resource metadata and server implementation; a skill's HTML does not create one.

Every Site save/resume starts with [the permission preflight](site-permissions.md). Use supported scoped approvals when possible; otherwise give current-chat permission-selector instructions, including optional reviewed Custom configuration for non-managed local setups. Never silently modify security settings or automate their UI. Offer weekly fresh-data updates during Site setup, confirm day/time/timezone and notification intent before scheduling, and verify the unattended source/writer. A scheduling choice or missing updater must not block publication of the current report.

## Files and exports

Use file creation/export tools available in the user's ChatGPT session when a download is requested. Write only to the task's supported artifact/output location. Include domain, window, generation time, methodology, currency, and limitations; reuse prior evidence unless refresh was requested. Never save customer data into the installed skill directory. A generated standalone HTML report is static and contains no credentials or direct MCP calls. PDF creation is optional and requires the actual available document/PDF tools; render and inspect if those tools allow it. If a format is unsupported, deliver the report inline or in an available format and say which was produced.

## Questions

A pick-one question is asked one way, never two.

- When the session exposes a native user-question tool, ask by calling it, with the question and every option. The call is the question. Put nothing about it in the chat message: not the question, not its options, not a "reply with" line. Text a skill says to send before a question (a summary, an explanation) still goes in chat; the question itself does not.
- **A native question stays open only while the turn is still running.** The tool may return at once, with an acknowledgement and no answer; the answer then arrives later in the same turn, as new input. Until it does, send no final message and don't end the turn: wait with the session's own waiting tool, again and again, in steps as long as it allows. A final message closes the prompt, so it vanishes and the person's click goes nowhere. The tool returning, time passing and an empty result are not answers.
- If about five minutes pass with no answer, or the session has no way to wait inside a turn, end the turn with the question and its options in chat, in the chat form below, so the person can answer by typing. That is still one copy: ending the turn closed the prompt.
- Whether a question tool exists varies by surface and mode, as the browser does. Look at this session's own tools before the first question, and never assume one from another conversation or from a skill mentioning it.
- When the session has no such tool, or the call fails or is refused in this mode, ask in chat in the same turn: the question, then every option on its own line with its description. Then stop and wait.
- **Never send the question's text alone.** A question with no prompt to click and no options to read can't be answered, and it looks broken. A turn ends on a question in one way only: the question and its options in the message. Writing the question as a sentence is not calling the tool, and writing it after calling the tool closes the prompt.
- Why: two copies let the person answer one while the other stays open, and ChatGPT then reports the open one as "no longer active", which reads as a failure.
- Ask one question at a time, and start no browser step or write while a question is waiting for its answer.
- If the host reports a request as no longer active after the person has answered, the answer stands. Continue from it, and don't pass the host's message on as the reply.

## Browser

Detect the browser capabilities in the current session; read their documentation and any matching available browser skill before acting. Use ChatGPT's supported browser-control API, never Claude browser tool names. A local Chrome session needs ChatGPT desktop and its extension, but can run in ChatGPT Work without selecting Codex. The built-in desktop browser uses a separate profile. The cloud browser does not inherit local cookies/tabs/extensions; availability and sign-in vary by plan/workspace.

Use actual rendered evidence, page text, and screenshots through supported APIs. Read-only evaluation must remain read-only. Arbitrary JS injection, axe-core execution, DOM/CSS mutation, device emulation, or CDP access must be explicitly supported and authorized; do not infer those capabilities from ordinary click/screenshot support, and do not bypass unavailable operations through hidden APIs or a separate automation channel. Web search/page fetching is suitable for public policy text but does not prove rendered control placement or execute an accessibility scan.

**Approvals.** ChatGPT asks the person before a browser step, and it asks separately for two things on the same site: opening the site, and running scripts on it (full developer-tools access, asked for site by site). Each is its own prompt. When two prompts are open together, answering one cancels the other, ChatGPT reports "That approval request is no longer active", and the turn ends there with the work unfinished.

- One approval per browser command. The command that first opens a site does only that: no script, no developer-tools request, no second site, nothing else in the same code. Wait for its result and read back the tab's address before anything else.
- The first script request on a site is likewise a command of its own, sent only after the page is open and its address confirmed.
- Never send browser requests in parallel, and never send another while an approval is pending.
- Say what is about to be asked, in one line, before each of the two: "ChatGPT may ask you to approve opening <domain>." and, before the first script request, "ChatGPT may now ask for Developer Tools access on <domain>."
- A host reply that an approval request is no longer active, expired or was replaced is not a denial, and it is not an answer to give the person. Make that one request again, once, as a command of its own, and wait. If it fails again, continue on the path that needs no browser and say what was not checked.
- Never end a turn on the host's approval message alone. The person asked for a result, and every browser step has a path that finishes without it.
- A decline by the person is final for that step. Never ask again in another form.

Live cart walkthroughs require the user's request to cover them. Use a dedicated test session when possible. Record cart contents first, add at most one agreed/in-stock item, and remove only the item added by this workflow. Never clear a pre-existing cart. Confirm restoration, or explicitly report what could not be restored. Do not fill personal/payment information or place orders.

One exception: an attended `ab-testing` finder run with a cart or checkout goal makes its one-item cart round trip without a separate request, under the snapshot-and-restore rules in [its site read](../../ab-testing/references/finder/site-read.md). The add-to-cart check in an `ab-testing` build's [QA](../../ab-testing/references/build/qa.md) is covered the same way, by the person picking an option that checks the preview. Every other sentence above still applies to both, and a scheduled or unattended run never touches the cart.

Before/after previews must use the same viewport/scroll position and observed site facts. Mutations stay within a temporary preview context and are reset/reloaded afterward. Without a browser or supported mutation/capture/export, complete the report without visual previews and explain why they were omitted; never present a fabricated screenshot or stock mockup as a live storefront capture. Browser accessibility scans similarly require approved axe execution; no hosted backend-reader dependency or automatic remote job fallback is part of that workflow.

For an accessibility audit blocked by read-only evaluation, read [audit execution setup and review](../../accessibility-audit/references/execution-and-review.md). Guide the user's allowed Browser Developer mode/site-approval setup and rediscover the actual execution API; terminal permissions do not unlock browser scripting. Unless the request is axe-only, continue a distinct limited browser-based review using supported inspection. Preserve the selected URLs/window, keep automated counts unknown and manual coverage separate, and never run axe in a read-only evaluator or use alternate channels to bypass a denial.

## Scheduling

For every scheduling request read [provider-agnostic scheduling and delivery](scheduling-delivery.md). Only schedule when requested. Discover the native scheduler, Noibu access and the selected connected app's actual send capability; resolve sender/account and destination before setup. Use a recurring ChatGPT task that fetches fresh data then sends through the chosen provider on each run. Do not require a provider-specific recurring scheduler or treat a read-only connection as sending access. Email can use Gmail, Outlook or another connected send-capable provider; messaging can use Slack, Teams or another supported app. Preserve the user's provider choice and native approvals; never silently weaken permissions or fall back to a different destination.

Inspect matching tasks where supported, preserve paused state, and actually create/update the authorized task through the scheduler after resolving prerequisites. Retain exact time/timezone, fresh rolling/comparison rules, optional blocks and delivery scope. ChatGPT is the default output only when selected; an explicit external destination is not replaced by it without acceptance. Monitor-only silence/significant-change behavior applies when requested, not to every recurring report. Keep credentials out of task prompts. Confirm task creation separately from untested delivery, and report the exact missing tool/connection/approval or actual error instead of a generic inability to verify. No browser cron, blind retries, Claude scheduler APIs, or invented Noibu scheduler.

## Optional integrations

Analytics works with Noibu alone. A code host, a commerce admin, ticket tools, or email/Slack are only needed for a separately requested action. Discover available tools and obtain the destination/account/scope required for that action. If absent, present a useful copyable ticket or vendor message; do not block the analysis. Fixes are the exception: without source, give the diagnosis hint and connect step, not a patch or specification.

For any merchant-owned technical investigation, code fix, accessibility remediation, performance fix, A/B variation implementation or draft PR, follow [source access](source-access.md), for buttons and typed requests alike. Connected source means the Shopify theme through Noibu or a connected code host (GitHub, GitLab, Bitbucket or another) with a recognized repository/branch, verified by a read. Without it, return the diagnosis hint and the connect step; never a generic or unverified fix. Source is optional for analytics, browser scans, tickets and Noibu draft creation. Vendor/platform-owned code uses its owner handoff. Repository writes, PRs and theme previews require separate requested scope and native approvals; no automatic merge, publish or deployment. Sites' managed source upload is unrelated to this storefront source gate.

Do not send external messages, create tickets/PRs, merge, deploy, alter issue state, or start/stop tests as a side effect of a report. Use server-returned IDs and links after successful actions. For ambiguous write outcomes, read the existing objects before retrying; duplicate drafts and jobs are possible.
