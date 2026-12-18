---
name: ab-testing
description: Find A/B tests for a Noibu-monitored store from its data and live site, prototype a variation, create the Noibu draft, and build it (variation code, pull request or Shopify theme preview, QA, start). Use for "what should we A/B test", CRO ideas, or prototyping, creating or implementing a test.
---

# A/B testing

This skill replaces `ab-test-opportunity-finder`. A request, scheduled task or board action that names that skill is handled here.

- Read [shared query guidance](../querying-noibu-data/SKILL.md) and [runtime/actions](../querying-noibu-data/references/chatgpt-runtime.md). Use skill `ab-testing` in call metadata.
- Question text, option labels and sentences marked "as written" in this skill's files are fixed wording. Ask a pick-one question as [runtime](../querying-noibu-data/references/chatgpt-runtime.md) says under "Questions": by calling the session's native question tool when there is one, with nothing about it in chat, and keeping the turn open until the answer arrives; otherwise as the question and every option with its description in chat. Never the question's text alone. Never pick for the person, and start nothing while a question is open.

## Start

1. Resolve the store. Keep its UUID for every Noibu call.
2. If a prototype is open in this conversation (a `prototype/<key>/state.json` says `editing` or `confirmed`), read [the prototype](references/prototype/README.md) before answering: a typed message is most likely an edit to it. If a build is under way (a `build/<key>/state.json`), read [the build](references/build/README.md) and that file first.
3. A board action, or a typed request about tests this conversation already found ("preview test 2", "create test 2", "implement test 2", "show the drafts"), goes to "After the board" below.
4. Otherwise ask the first question, unless the request already decides it:
   - Question: "What would you like to do for <domain>?"
   - "Find A/B test opportunities": "Analyze the last 30 days of data and the live site for ranked test ideas, plus the drafts you already have in Noibu."
   - "Create a specific A/B test": "Describe the change you want to test and I'll build a prototype of it."
   - Skip it for "what should we A/B test", "find test ideas" or "ideas to lift add to cart" (find, passing the goal through), and for a request that describes a change, such as "test a sticky add to cart on mobile" (create a specific test, with the change in hand).
   - Skip it for a hand-off from another Noibu skill, which opens "Find A/B test opportunities for <domain>, focused on a problem found by …", and for a request to find tests for a finding that product, checkout or segment analysis reported here ("find A/B tests for this finding"). Both are find, passing the goal and the focus through.
5. A scheduled or unattended run never asks. It finds opportunities for the goal it was set up with, and never builds a prototype.

## Find A/B test opportunities

1. Read [goal and readiness](references/finder/goal-and-readiness.md): read the metric list from Noibu, ask the goal question, check for [script access](references/script-access.md) and ask for it once when it's off, say the opening line, and run readiness. Readiness can end the run (no data, or too little traffic) or switch goals (checkout on another domain, events not instrumented).
   - **A hand-off with a focus** (a page and a diagnosed problem from another Noibu skill): read [the focused run](references/finder/focus.md) too, and run these steps as it changes them: no goal question, the focus page read in place of the top page of its type, and tests that address the problem ranked first.
2. Read [the phases](references/finder/phases.md), [the query battery](references/noibu-query-battery.md), the goal's file under `references/goals/`, and [the site read](references/finder/site-read.md). Run the two query batches and read the live site at the level the session allows.
3. Synthesize as the phases describe, checking every survivor against [platform restrictions](references/platform-restrictions.md).
4. Write `page.json` per [output format](references/output-format.md), using the mapping in [draft creation](references/create-drafts.md). Run `scripts/build_page.py`, build the board with the command it prints, and show it inline in the reply ([presentation](../querying-noibu-data/references/presentation.md)) followed by the line it prints. The board comes only from those two scripts; never write its HTML by hand.

## Create a specific A/B test

1. If the change isn't described yet, send this as the whole reply, as written, and wait:

   > What would you like to test on <domain>? Tell me the change, which page it's on, and (if you know) what it should improve, for example add to cart rate, checkout starts, checkout completes, or product page views.

2. Run the narrow pass in [the phases](references/finder/phases.md): platform check, the data for that page and metric, the live read of that page, and the drafts check. It ends in [the prototype](references/prototype/README.md) of that one test.

## After the board

The board is shown once, when a find run ends, and never again: a created draft and a confirmed design end on that test's summary table and the question of what to automate ([run modes](references/build/run-modes.md)).

- **Preview test** (a click, or typed: "preview test 2", "show me a prototype", "can I see it working first"): [the prototype](references/prototype/README.md). It builds a working copy of the page with the variation on it as an HTML file to open, which the person changes by typing. A draft in Noibu is previewed the same way, by naming it.
- **Create A/B test in Noibu** (a click or the same request typed): [draft creation](references/create-drafts.md).
- **Automate the implementation** (a click on a drafted test, or typed: "implement test 2", "build the free shipping draft", "take draft 987 live"): [the build](references/build/README.md). It asks what to automate before doing anything, then does only that. "Start the test" goes to its [hand-off and start](references/build/handoff-and-start.md).
- **A question about a test** ("what does test 2 measure?"): a few lines from that test in `candidates.json`.
- **"Show the drafts":** the drafts table, as [draft creation](references/create-drafts.md) describes.
- **Save, download or schedule:** [presentation actions](../querying-noibu-data/references/presentation-actions.md) and [connected delivery](../querying-noibu-data/references/scheduling-delivery.md). A schedule keeps the goal and the targeting rules.
- This conversation's `candidates.json` and the domain's drafts in Noibu are the only sources of tests. Don't load tests from an earlier conversation: they were ranked against data and a site that have since moved on. Offer a fresh run instead.

## Rules

- **A find run is never shortened.** However narrow the request (one finding, one page), it runs all four steps and ends on the board. Tests are never listed in chat instead, except as [the phases](references/finder/phases.md) say when the board can't be built, and `candidates.json` is never written by hand.
- **Writes need a request.** A find run changes nothing in Noibu. A draft is created only when the person asks for that test or picks a build option. Nothing pauses or stops a test as part of a run.
- **A build does only what the chosen option promised.** Code is written only from the store's connected source. The person merges and publishes. Theme files go only to an unpublished preview theme the build made. A test is started only after its code is proven live and the person confirms the start then. A scheduled run never builds.
- **A prototype is only a page to look at.** It never creates a test, writes to the store, a theme or a repository, or starts anything, and it is built only when a person asks for it in an attended conversation.
- **The site read has three levels:** read by script, viewed in a browser, or not checked. Use the highest one the session allows and say which was reached. When scripts can't run, [ask for script access](references/script-access.md) once per conversation, never in a scheduled run, and carry on without it after a no.
- **The cart.** For a cart or checkout goal, or all goals, an attended run adds one item to the cart, reads the cart, and puts the cart back exactly as it was, without asking first. It never clears a cart, never fills a checkout field and never places an order. A scheduled run never touches the cart. [The cart path](references/goals/cart-path.md) has the rules.
- **Selectors come only from a scripted read.** Never invent one.
- Null or missing data is not zero and is not a finding. Keep measured fact, correlation and hypothesis apart. Every number comes from this run.
- No expected lift, sample size or run length: Noibu computes the days to a verdict at setup.
- A link to Noibu comes from a tool result or a verified id ([console links](../querying-noibu-data/references/console-urls.md)).
- Runtime files (`page.json`, `walkthrough.json`, the derived files, the board, `prototype/` and `build/`) go in the task's output folder, never in the skill folder.
