# Recommending an A/B test

Read this once an answer will carry an A/B test action ([the skill](../SKILL.md), "Follow-ups", decides when it does), and again when the person accepts the offer or asks for tests for the finding.

The answer itself does not change: the cause, the evidence behind it, the recommended actions. This file says how the test action and its offer line are written, and what the A/B test run is given to work from.

This skill says which shoppers, which page and what to improve. The change to test is the A/B test run's to find: it reads the live page and finds the test.

## Before writing

- An answer carries one test action: several causes on the same page for the same segment go into the one brief.
- Whether the segment has enough visits for a test to reach a result is the A/B test run's check.
- A test can be aimed at a device type, a country, or a UTM source, medium or campaign. A segment that is one of those is the test's audience. A segment that isn't (a browser, an in-app browser, an operating system) can't be: the audience is the device type or campaign it sits in, and the Problem line says where inside it the gap shows.
- A fault the answer suspects and hasn't checked (a button that may not respond in one browser) goes in the Problem line, marked unverified, so the A/B test run checks it on the live page. Fix first is only for an error or performance problem the answer found.

## The brief

Work the brief out before writing the action. Every value comes from the evidence this answer already gathered. Don't run a query to fill a line; write the fallback shown.

| Line | Content | When the evidence doesn't say |
| --- | --- | --- |
| **Goal** | The step the segment isn't taking, as the metric to improve (table below) | Increase checkout completes: the segment's conversion rate is what the finding measured |
| **Page** | The page where the segment stops: its name and the URL path the landing page breakdown returned, taking the one with the most sessions | Its name and page type, "no URL". Never build a URL |
| **Audience** | The segment: a device type, a country, or a UTM source, medium or campaign. Two conditions when the evidence shows both matter (a campaign on mobile) | Always known |
| **Problem** | Where the segment falls behind and what was ruled out, in one sentence, plus anything specific the answer found on the page. "Likely" for what was inferred, not measured | Always known |
| **Evidence** | Up to 3 of the numbers behind it, each with its base, what it is compared to and the date range | Always known |
| **Fix first** | An error or performance problem this answer found on the same page, in plain words | "none" |

Choosing the goal:

| What the evidence shows | Goal | Page |
| --- | --- | --- |
| The segment lands and leaves, or views products and doesn't add (the funnel stage breakdown stops before add to cart) | Increase add to cart rate | Its top landing page, or the product pages |
| The segment adds to cart and doesn't start checkout | Increase checkout starts | The cart |
| The segment starts checkout and doesn't complete the order | Increase checkout completes | The checkout |
| The page is known and the step isn't (a focused answer where the funnel stage breakdown didn't run) | Increase checkout completes | Its top landing page |

## What the person sees

The A/B test is one of the recommended actions, not a section of its own. The action already recommended for the cause stays as written, and the test is added after it in the same form: a row beside rows, a bullet beside bullets, a numbered item beside numbered items, a sentence beside a sentence. It gets no heading, and it is never a bullet or a paragraph under a table of the other actions.

Like the other actions, it is one concrete step and the check that confirms it:

```markdown
**A/B test [page name]** ([URL path]) to [the goal, in lower case] for [audience]. [Where the segment falls behind], and [what the answer ruled out] doesn't explain it, so the page itself is the likely cause, not a proven one. A test shows whether changing it moves the number for these shoppers before the change reaches everyone. Check: the test's result on [the goal's metric].
```

The second sentence says where the segment falls behind and what was ruled out, from this answer's own evidence. When the answer also found something specific on the page, name it there.

Leave out the URL path when the brief has no URL. For example:

> **A/B test the Summer Sale page** (/collections/summer-sale) to increase add to cart rate for shoppers from the Summer Sale paid social campaign. These shoppers land on the page and leave without adding anything, and no error, slow page or broken link explains it, so the page itself is the likely cause, not a proven one. A test shows whether changing it moves the number for these shoppers before the change reaches everyone. Check: the test's result on add to cart rate.

The action then ends with the offer line. It is fixed wording, sent as written:

```markdown
Want to explore A/B test ideas for this?
```

The line is part of the action, not the end of the answer. In a bullet or a numbered item it is a paragraph of its own inside the item: a blank line, then the line indented to the item's text.

```markdown
- **A/B test the Summer Sale page** (/collections/summer-sale) to increase add to cart rate for shoppers from the Summer Sale paid social campaign. These shoppers land on the page and leave without adding anything, and no error, slow page or broken link explains it, so the page itself is the likely cause, not a proven one. A test shows whether changing it moves the number for these shoppers before the change reaches everyone. Check: the test's result on add to cart rate.

  Want to explore A/B test ideas for this?
```

When the action is a sentence in a paragraph, the line is the next paragraph.

When the actions are a table, the test is its last row, with each cell filled as the table's other rows are. The action cell holds the first two sentences of the action. The cell for the check (its verification or "confirms" column) holds "The test's result on [the goal's metric]". A priority or owner cell is filled on the same scale as the rows above. The offer line is the first paragraph after the table, with nothing between them.

- **Nothing comes between the action and its offer line**, and the line is not repeated at the end of the answer.
- **When the answer already ends with another offer** (a full review, more data), that offer stays as written at the end and the offer line stays in the action. A bare "yes" that doesn't say which gets one short question asking which.
- **The action stops at the page, the goal and the audience.** The change to test, the expected lift and how long the test runs are the A/B test run's to work out. When the action beside it already names a change to the page, the test action doesn't repeat it.
- **When the brief has a Fix first** (the same answer also found an error or a performance problem on this page): write the test action with the other actions, before the technical diagnosis, and open it with "Once [the problem] is fixed," because a test on a page with a known fault measures the fault. In place of the offer line, the action itself ends with "Ask me to find the tests when it is."
- The action never names a skill or a file, and the brief is never shown.

## When the person says yes

A "yes" to the offer line, a request to find the tests after a fix, or any request to find tests for a finding this skill reported. When the answer made no offer, work the brief out first ("The brief" above); the request still gets the whole run below.

1. Read [the A/B testing skill](../../ab-testing/SKILL.md) and carry on from its "Start" in the same turn. The person is not asked to repeat the request or to call anything by name.
2. The brief is the request that skill works from, in exactly this shape. It recognizes a hand-off by the first line:

   ```text
   Find A/B test opportunities for [domain], focused on a problem found by segment-analysis.
   Goal: [goal]
   Page: [name], [URL path]            (or: [name], a [page type] page, no URL)
   Audience: [the segment: device, country, or UTM source / medium / campaign]
   Problem: [where the segment falls behind, what was ruled out, anything found on the page: one sentence]
   Evidence: [up to 3 numbers, each with its base and the date range]
   Fix first: [the problem]            (or: none)
   ```

3. From there that skill's own rules run the turn: its script-access check, its opening line, its board, and `ab-testing` as the skill in call metadata. It is the whole find run however narrow the finding: both query batches, the site read, and the board built by that skill's scripts. Never a shorter version of this skill's own: no list or table of test ideas in chat, and no candidates file written by hand. Add nothing of this skill's before or after: no intro, no recap of the answer, no segment board.

The yes asks for test ideas and nothing more. No draft is created and nothing in Noibu changes until the person asks for that on the board.

A "no", or a reply about something else: carry on with what they asked. The offer is made once per finding.
