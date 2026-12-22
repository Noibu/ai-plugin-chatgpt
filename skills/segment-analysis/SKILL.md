---
name: segment-analysis
description: Compare devices, countries, channels, and campaigns using Noibu, identify conversion regressions, and provide an interactive report with investigation, dashboard, export, and scheduling actions.
---

# Segment conversion analysis

- Read [shared query guidance](../querying-noibu-data/SKILL.md) and [runtime/actions](../querying-noibu-data/references/chatgpt-runtime.md). Use skill `segment-analysis`; resolve the store and saved context. Default to 30 days.
- Focused questions need only relevant queries. For a full review, follow [queries](references/queries.md):
  - Fetch device, country and UTM source/medium aggregates plus a direct whole-domain baseline.
  - Compare channels with peers of similar intent/objective; compare devices with their own history. Use equal halves with exact dates for within-window device ratios.
  - Assess traffic quality and sparse purchases; zero conversion or geography alone does not identify bots.
  - Select up to three supported signals and run campaign, landing-page or funnel follow-ups.

## Dashboard and opportunities

Use the packaged [inline presentation](../querying-noibu-data/references/presentation.md).

- Lead with one or two measured conclusions.
- Overview: site-wide/mobile/desktop conversion, purchasing/session denominators, exact window/timezone and a few nonduplicative country/channel highlights. No mandatory funnel.
- Under Show more/Show less, use three `placement: "overview"` tables when supported: Countries, Best converting channels, Most visited channels. Include Sessions/CVR/Revenue per session with measured currency components kept separate.
- State each ranking's volume filter, population and top-N bounds. A capped result cannot establish a global winner. Retain five-row previews/all rows; history/campaign/landing tables use `supporting`.
- Use up to three visible `overviewNotes` for material attribution, reconciliation or currency caveats; retain detailed evidence too.
- Each top opportunity has a factual tag, specific cohort, actual traffic unit and concise evidence; `fix` holds expandable investigation/verification.
- Keep **Save as Live Site** directly after dashboard content, then opportunities, then separate **Download & schedule** controls. Shared styling supplies light panels and orange measured declines.

## Finish the report

A full report is finished only when the interactive report, with its buttons, is in the reply. Text, tables and button names in bold are not the report. Before the final answer:

1. Read all of [build the report](../querying-noibu-data/references/build-report.md), from its first line to its last. Don't search it or read part of it.
2. Write the results to `report.json` and run `../querying-noibu-data/scripts/build_presentation.py report.json --output noibu-report.html` with `python3`.
3. Show the file it makes inline in the reply, and check it as that reference says.

One narrow question, a follow-up on a finding and a scheduled delivery are not full reports. For anything else, answer in text only when a step was tried and failed: then use that reference's fallback and say so in one line.

## Interpretation

- A stable device gap is not a regression. A worsening ratio driven by faster desktop improvement or traffic mix does not prove mobile deteriorated.
- Separate country opportunity, channel intent and campaign objective; exposure is not proven blocked users or lost orders.
- Do not merge source/medium aliases or call all unattributed sessions Direct without evidence.
- Missing UTM share needs a complete unattributed aggregate and whole-domain denominator, not overlapping cohort sums. Missing tags do not prove a tracking defect.
- For absent paid-traffic UTM rows, use the shared guide's referrer-parameter recovery and label results a lower bound.
- Preserve low-volume uncertainty, count discrepancies and currency boundaries; do not invent signals to fill cards.

## Follow-ups

- Investigate retains the selected evidence. Route genuine technical findings to tech-diagnosis and [source access](../querying-noibu-data/references/source-access.md), not ordinary marketing findings.
- Know where in the funnel the segment falls behind its peers before naming a cause: when the funnel stage breakdown ([queries](references/queries.md), Step 3) hasn't run for this segment, run it.
- An Investigate answer, and any other answer in the conversation that pins a segment's gap to a page or a step (a "why" question, a drill-down into one campaign, browser or landing page), ends on its recommended actions: each one concrete step and the check that confirms it. A check still to run is one of those actions, not a closing paragraph. Only an offer to do a next step follows them. A full review's board and a scheduled report are not such answers: their cards carry Investigate.
- **An A/B test as one more recommended action.** Decide this for every such answer before sending it. The actions already written stay, and the test is added beside them, written as [recommending an A/B test](references/ab-test.md) says, when the evidence already holds all of these:
  - the segment falls behind its peers at a named page or step (the page it lands on, a product page, the cart, the start or the end of checkout)
  - nothing the answer found accounts for the whole gap at that step (an error that blocks the page for these shoppers, an outage, a market the store can't sell to). An error or slow page that explains only part of it doesn't hold the test back: it becomes the brief's Fix first. Nor does a fault that is only suspected: the action that checks it comes first and the test follows it.
  - the evidence window is at least 7 days and the segment clears the traffic threshold ([queries](references/queries.md), Step 3)
  - what to change on that page is still an open question (which part of the page is behind the gap can stay unknown: the A/B test run finds it)
  - the `ab-testing` skill is among this session's skills

  Otherwise the answer carries no test and doesn't mention one. A finding gets the offer once: a later answer about the same page and problem leaves the test out. A campaign, channel or market action for the same finding sits beside the test: the campaign action changes who arrives, the test changes what they find.
- **A/B test hand-off.** A "yes" to the action's offer, or any request to find A/B tests for a finding this skill reported (whether or not the answer offered one), is never answered from this skill: no test ideas, no table of tests and no candidates file of its own. Work out the brief and run the A/B testing skill's whole find run, as [the same reference](references/ab-test.md) says ("When the person says yes"). It ends on that skill's board.
- Site saves use [persistent dashboards](../querying-noibu-data/references/connected-dashboard.md) and [permission preflight](../querying-noibu-data/references/site-permissions.md), including the confirmed weekly-refresh offer.
- **Schedule Insights** uses [shared connected delivery](../querying-noibu-data/references/scheduling-delivery.md), fresh rolling scope and the confirmed equal-half/other baselines. Daily is not offered here.
