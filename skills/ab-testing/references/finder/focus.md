# A focused find run (a page and a problem handed over by another skill)

Read this with [goal and readiness](goal-and-readiness.md) when a find run starts, and only when the request carries a focus.

A focus is the brief another Noibu skill works out once it has pinned a problem to one page and the person has asked for tests that address it (`product-analysis`, `checkout-analysis` or `segment-analysis`). Its first line is "Find A/B test opportunities for \<domain\>, focused on a problem found by \<skill\>." and the lines in the table below follow it. The brief is this run's request. It is never shown to the person.

**A request with no brief.** When the person asks for tests for a finding one of those skills reported in this conversation ("find A/B tests for this finding") and no brief came with it, write the brief first from that answer's evidence, as "The brief" says in that skill's file ([product](../../../product-analysis/references/ab-test.md), [checkout](../../../checkout-analysis/references/ab-test.md), [segment](../../../segment-analysis/references/ab-test.md)). Then run as below.

A focused run is a find run with nothing removed: the same script-access check, the same readiness check, the same two batches, the same site read, the same bar for a test, the same board. The focus changes three things only: which questions are skipped, which page is read, and which tests rank first. The brief names no change to make; finding one is this run's job. A request that describes the change itself is a specific test, never a focus.

## What the brief carries

| Line | What the run does with it |
| --- | --- |
| **Goal** | The metric to improve, in plain words. It is the run's goal: match it to the catalogue as [goal and readiness](goal-and-readiness.md) says ("Skip the question when the request already states a goal"), including that file's answer for a metric Noibu can't test. So the first question and the goal question are both skipped. A page-views goal takes its pages from this line too ("Increase product page views" is Product pages); ask the pages question only when the line doesn't say. |
| **Page** | The focus page: its name and URL path, or its name and page type with "no URL" when the other skill had none. Never guess a URL from a name. |
| **Audience** | The shoppers the problem was found in: a device type, a country, a UTM source, medium or campaign, or "all shoppers". A lead for targeting, nothing more. |
| **Problem** | One sentence: the diagnosed cause on the page, or, when the other skill could only place the drop, where it sits and what was ruled out. A hypothesis to check against this run's data and the live page, never a fact to repeat. |
| **Evidence** | The other skill's numbers, with their date range. They say where to look. They are never cited: every number on the board comes from this run's queries, on this run's window. |
| **Fix first** | An error or performance problem found on the same page, or "none". |

A missing line is skipped. A brief with no Goal line gets the most direct catalogue metric for its problem; ask the goal question only when two are equally direct.

## What changes in the run

**Before the data.** No goal question (above). Script access, the opening line and readiness are as written in [goal and readiness](goal-and-readiness.md). When readiness switches the goal (split checkout, events not instrumented), its own rules apply. The focus page stays when the new goal can be measured on it (a product page under a page-view goal). When it can't (the cart or a checkout step on a split-checkout store, where checkout metrics are off), the focus is dropped: finish as an ordinary run for the goal chosen, and add one `caveats` line saying the problem at that page can't be tested on a split-domain store yet. A brief whose domain is itself the checkout host (`checkout.`, `secure.` or `pay.`) is that same case: run against the storefront sibling. When readiness ends the run, the run ends there.

**Batch 1.** Every query in [the battery](../noibu-query-battery.md) as written, plus one when the Page line has a URL: #5's measures on `noibu_get_page_visits`, filtered URL CONTAINS the focus path, grouped by DEVICE_TYPE. It gives the focus page's own visits, add to cart rate and scroll reach per device on this run's window, to set against the template peers #5 lists. If it returns no visits, the page had no traffic in the window: add one `caveats` line saying so and finish as an ordinary run for the goal.

**The site read and #9.** The focus page takes the place of the top page of its type, at whichever level [the site read](site-read.md) reaches.

- Scripted: a product page is read with the script the goal's file names for the product page (`read_pdp.js`, or `pdp_cart.js` when the goal has a cart path, which then starts from this product); a collection page with `read_collection.js`. When the goal's file reads no page of that type, add the one read. Any other URL is read as [the page-views goal](../goals/page-views.md) reads "Viewed page: \<URL\>".
- Viewed: look at the focus page where the snapshot read would look at the top page of its type.
- A focus page that could not be read is "not checked" and removes nothing. Read the next URL of its kind as the site read says, for the template, and add one `caveats` line saying the focus page itself was not read.
- The focus adds no cart step. The cart is touched only when the goal has a cart path, under [the cart path](../goals/cart-path.md)'s rules.

#9's surfaces include the focus URL, and #10 runs for the focus path when the Audience line is a UTM condition or the brief calls the page a landing page. With no URL in the brief, the goal's usual pages are read.

**Candidates** ([phases](phases.md), section 1). A candidate *addresses the focus* when its change sits on the focus page or that page's template, and its mechanism acts on the problem the brief describes: the named cause when there is one, otherwise the step shoppers aren't taking on that page. Every other candidate is carried as in any run.

**Synthesis** ([phases](phases.md), section 2). The rules run unchanged, with these additions:

- **The problem is checked, not assumed.** When this run's data doesn't show the gap the brief describes (the focus page performs like its template peers), or the live page shows the diagnosis was wrong (what was said to be missing is there), no candidate rests on it.
- **A defect is still not a test** (rule 2). If the read shows the problem is something broken or missing on the page, write no test whose whole change is fixing it, and add one `caveats` line saying so. Other tests on that page stay. The brief's Fix first line, checked against Batch 1 #6, becomes the `fixFirst` note of every test on that surface.
- **One page or its template.** A problem found on one product is often the template's. When #5's peers share the gap, write the test for the template and name the focus page in `why` as where it showed. When the gap is that page's alone, the test's `surface` is that page, and `devNotes` say the change is limited to it ([platform restrictions](../platform-restrictions.md), blast radius).
- **Audience.** Targeting follows [output format](../output-format.md) ("Targeting"): a device, country or UTM condition only when this run's numbers show the gap lives there (the focus page's device rows, #2's country sibling, #10).
- **A focus page the store can't change** (rule 3). When [platform restrictions](../platform-restrictions.md) rules the focus page out as a surface (a checkout step on Shopify, for one), the focus moves to the nearest page before it that can hold a variation, usually the cart, with the goal's metric unchanged. One `caveats` line says so in plain words.
- **Ranking** (rule 6). Tests that address the focus come first, in the usual order among themselves. The goal's other survivors follow, in the usual order. The count stays 3 to 6 in all. The bar does not drop for a focus test, and no test is written to fill the focus.
- **Nothing for the focus survived.** The board shows the goal's other tests, and one `caveats` line says in plain words that no test for the focus page passed, and why ("No test for the Trail Runner page passed the checks: its add to cart button already shows without scrolling on mobile."). The candidates themselves still go in `run.killed`. When no test survived at all, the run ends as "no tests" does in any run.

A focused run's `caveats` lines go first, so the board's "Notes:" line shows them.

Everything after synthesis (the prototype hints, `page.json`, the board and its closing text) is unchanged. A schedule made from a focused run's board keeps the goal, as any schedule does. It does not keep the focus.
