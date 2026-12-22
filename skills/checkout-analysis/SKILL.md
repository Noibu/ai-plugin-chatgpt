---
name: checkout-analysis
description: Analyze Noibu checkout performance, funnel drop-off, payment and delivery mix, abandonment, and technical issues with an interactive investigation board, dashboard, export, and scheduling actions.
---

# Checkout performance

- Read [shared query guidance](../querying-noibu-data/SKILL.md) and [runtime/actions](../querying-noibu-data/references/chatgpt-runtime.md). Use skill `checkout-analysis`; resolve the store and saved business context.
- Default to the last 30 days versus the immediately preceding equal window; honor requested dates.
- Focused questions use only relevant [queries](references/queries.md). For a full review:
  - Fetch Q1–Q7, Q1b when row-level fields exist, and prior counterparts; independent aggregates can run together.
  - Use distinct sessions reaching at least each stage. Express checkout may skip intermediate events.
  - Compare each segment with its own prior window. Candidate regressions are ≥3 pp absolute or ≥10% relative with sufficient traffic; rank up to three supported findings.
  - Run targeted follow-ups. Route merchant technical causes to tech-diagnosis; give UX/operations findings a concrete next check and verification plan.

## Report

Use the packaged [inline presentation](../querying-noibu-data/references/presentation.md).

- Lead with one or two measured conclusions.
- Overview: compact population/cart reach, count-scaled cart → checkout → payment → completion funnel, completion/device/value highlights, supported abandonment rows and populated payment/delivery bars.
- Show exact windows, timezone, denominators, currency and express-checkout/coverage limits. Avoid duplicating KPIs as highlights.
- Put abandonment tables at `placement: "overview"`; supporting data is expandable. Label bounded samples and never extrapolate sample cart values to all abandoned sessions.
- Classify abandonment as observed behavior, not proven motives. Check continued product/category browsing before generic no-action. Payment/delivery mix measured only on purchases cannot establish gateway failure rates.
- Each numbered opportunity needs its cohort, current/prior denominators, signed pp/relative delta and `fix` containing **Next check** plus verification. Do not pad findings or treat tiny order movements as major opportunities.
- Missing slices stay omitted. With healthy completions but missing intermediate events, headline cart-to-completion rather than invented drops. An empty window warrants another date/store choice.
- Estimates need a formula/baseline and are not guaranteed recovery. Lower discount use alone does not prove coupon failure.

## Finish the report

A full report is finished only when the interactive report, with its buttons, is in the reply. Text, tables and button names in bold are not the report. Before the final answer:

1. Read all of [build the report](../querying-noibu-data/references/build-report.md), from its first line to its last. Don't search it or read part of it.
2. Write the results to `report.json` and run `../querying-noibu-data/scripts/build_presentation.py report.json --output noibu-report.html` with `python3`.
3. Show the file it makes inline in the reply, and check it as that reference says.

One narrow question, a follow-up on a finding and a scheduled delivery are not full reports. For anything else, answer in text only when a step was tried and failed: then use that reference's fallback and say so in one line.

## Follow-ups

- Preserve the tested light dashboard, **Save as Live Site** beneath dashboard content, investigation cards, and separate final Pages/download/scheduling controls.
- Investigate reuses the selected evidence; technical findings use [source access](../querying-noibu-data/references/source-access.md) for any fix, not ordinary UX/operations analysis.
- An Investigate answer, and any other answer in the conversation that pins a drop to the cart or a checkout step (a "why" question, a drill-down into one device, country or step), ends on its recommended actions: per cause, one concrete next check and what confirms it, or the technical diagnosis. A check still to run is one of those actions, not a closing paragraph. Only an offer to do a next step follows them. A full review's board and a scheduled report are not such answers: their cards carry Investigate.
- **An A/B test as one more recommended action.** Decide this for every such answer before sending it. The actions already written stay, and the test is added beside them, written as [recommending an A/B test](references/ab-test.md) says, when the evidence already holds all of these:
  - the drop is at a named step (cart → checkout, or one checkout step), and the answer says which shoppers it sits in (one device, one country, or everyone)
  - nothing the answer found accounts for the whole drop (an error that blocks the step, an outage, shoppers who can't buy). An error or slow page that explains only part of it doesn't hold the test back: it becomes the brief's Fix first. Nor does a fault that is only suspected: the action that checks it comes first and the test follows it.
  - the current window is at least 7 days and those shoppers clear the traffic threshold ([queries](references/queries.md), Step 4)
  - what to change at that step is still an open question (which part of the page is behind the drop can stay unknown: the A/B test run finds it)
  - the `ab-testing` skill is among this session's skills

  Otherwise the answer carries no test and doesn't mention one. A finding gets the offer once: a later answer about the same page and problem leaves the test out.
- **A/B test hand-off.** A "yes" to the action's offer, or any request to find A/B tests for a finding this skill reported (whether or not the answer offered one), is never answered from this skill: no test ideas, no table of tests and no candidates file of its own. Work out the brief and run the A/B testing skill's whole find run, as [the same reference](references/ab-test.md) says ("When the person says yes"). It ends on that skill's board.
- Site saves follow [persistent dashboards](../querying-noibu-data/references/connected-dashboard.md) and [permission preflight](../querying-noibu-data/references/site-permissions.md), including the confirmed weekly-refresh offer.
- Scheduling follows [connected delivery](../querying-noibu-data/references/scheduling-delivery.md), with fresh rolling comparisons; exports reuse evidence unless refresh is requested.
- Issue/status changes require an explicit request, exact issue and supported status. Analysis/rendering authorizes no writes.
