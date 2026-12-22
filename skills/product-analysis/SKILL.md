---
name: product-analysis
description: Analyze Noibu product and collection performance, add-to-cart opportunities, and purchase friction; present an interactive priority board with investigation, dashboard, export, and scheduling actions.
---

# Product and collection performance

- Read [shared query guidance](../querying-noibu-data/SKILL.md) and [runtime/actions](../querying-noibu-data/references/chatgpt-runtime.md). Use skill `product-analysis`; resolve the store and saved context. Default to 30 days.
- Focused questions use only necessary queries. For a full review, follow [queries](references/queries.md): products by views, product-page cart opportunities, collections and product types; compare suitable cohorts and run targeted follow-ups for supported signals.

## Dashboard and opportunities

Use the packaged [inline presentation](../querying-noibu-data/references/presentation.md), not a custom redesign.

- Lead with one or two measured conclusions.
- Keep session count, session conversion and measured median completed cart value/currency in `overviewContext`.
- Prefer a complete product-viewer cohort funnel: viewed product → cart → purchase. Name a focused cohort in `funnelContext`; never derive a store-wide funnel from top-N products. Any-cart purchase after viewing is not purchase of that product.
- Declare viewers/cart/all-session denominators and use counts for geometry. Missing stages stay omitted.
- Use two primary `placement: "overview"` tables, normally products and collections by sessions; other tables use `supporting`. Retain Show more/Show less, five-row previews and all source rows/full names. Numeric session counts may use `barColumn`.
- Label URL-based collection cohorts when events are sparse; omit unmeasured ATC, prices and revenue/session.
- Show the strongest two or three opportunities, fewer if warranted. Use a factual tag, specific product/collection, actual traffic unit and concise evidence with material limitations.
- Put the investigation/verification plan in `fix`, under **Investigation & verification**. Additional real signals retain their IDs/count; do not invent fillers.
- Keep **Save as Live Site** directly after dashboard content, then opportunities, then separate **Download & schedule** controls. Shared styling supplies light panels and orange measured declines.

## Finish the report

A full report is finished only when the interactive report, with its buttons, is in the reply. Text, tables and button names in bold are not the report. Before the final answer:

1. Read all of [build the report](../querying-noibu-data/references/build-report.md), from its first line to its last. Don't search it or read part of it.
2. Write the results to `report.json` and run `../querying-noibu-data/scripts/build_presentation.py report.json --output noibu-report.html` with `python3`.
3. Show the file it makes inline in the reply, and check it as that reference says.

One narrow question, a follow-up on a finding and a scheduled delivery are not full reports. For anything else, answer in text only when a step was tried and failed: then use that reference's fallback and say so in one line.

## Interpretation

- Whole-cart values are not product revenue; distinguish AOV from median value.
- Compare price tiers only with measured prices/confirmed context, not title guesses. Without credible peers, use measured cart-opportunity scores and funnel behavior.
- Title variants/localized URLs may split a product; disclose suspected duplicates rather than silently merging.
- Low scroll does not prove a control was unseen; country differences do not establish shipping restrictions; errors correlated with low conversion do not prove causation.
- Exposure is not proven blocked users or recoverable sales. Preserve attribution/identity limitations.

## Follow-ups

- Reuse evidence for Investigate and exports. Route technical causes to tech-diagnosis and [source access](../querying-noibu-data/references/source-access.md); normal analysis does not require source.
- An Investigate answer, and any other answer in the conversation that pins a gap to one page (a "why" question, a drill-down into one product, device or campaign), ends on its recommended actions: each one concrete step and the check that confirms it. They are always a bulleted list, one bullet per action with its check in the same bullet, never a table or a numbered list. A check still to run is one of those bullets, not a closing paragraph. Only an offer to do a next step follows them. A full review's board and a scheduled report are not such answers: their cards carry Investigate.
- **An A/B test as one more recommended action.** Decide this for every such answer before sending it. The actions already written stay, and the test is added beside them, written as [recommending an A/B test](references/ab-test.md) says, when the evidence already holds all of these:
  - the answer names something specific on one page as the likely cause (where the add to cart button sits, the page's layout or length, product content, merchandising, trust or shipping information, the path from cart to checkout), with a number that points to it
  - nothing the answer found accounts for the whole gap (an error that blocks the page, an outage, a product that can't be bought). An error or slow page that explains only part of it doesn't hold the test back: it becomes the brief's Fix first. Nor does a fault that is only suspected: the action that checks it comes first and the test follows it.
  - the evidence window is at least 7 days and the page's views clear the traffic threshold ([queries](references/queries.md), Step 4)
  - what to change on the page is still an open question
  - the `ab-testing` skill is among this session's skills

  Otherwise the answer carries no test and doesn't mention one. A finding gets the offer once: a later answer about the same page and problem leaves the test out.
- **A/B test hand-off.** A "yes" to the action's offer, or any request to find A/B tests for a finding this skill reported (whether or not the answer offered one), is never answered from this skill: no test ideas, no table of tests and no candidates file of its own. Work out the brief and run the A/B testing skill's whole find run, as [the same reference](references/ab-test.md) says ("When the person says yes"). It ends on that skill's board.
- Site saves use [persistent dashboards](../querying-noibu-data/references/connected-dashboard.md) and [permission preflight](../querying-noibu-data/references/site-permissions.md), including the confirmed weekly-refresh offer.
- **Schedule Insights** uses [shared connected delivery](../querying-noibu-data/references/scheduling-delivery.md) with fresh product scope, rolling windows and comparison rules. Daily is not offered here.
