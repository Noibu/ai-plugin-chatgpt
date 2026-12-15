# The find run after readiness, and the narrow pass

[Goal and readiness](goal-and-readiness.md) comes first. This file covers the data and site read, synthesis, building the board, and the narrow pass for one requested test.

The bar for a test is high: measured Noibu data and, when the session has a browser, a check against the live site. Analytics alone proposes features the store already has, calls working features broken and misses copy that contradicts policy. Expect the site read to remove one to three candidates. That is the run working.

## 1. Data and the site read

Run [the query battery](../noibu-query-battery.md) as it is written: Batch 1, then Batch 2, whose filters come from Batch 1. Copy each entry's `queryInput`; don't compose the JSON. There is never a third batch, and one extra query is allowed only when a result can't be interpreted without it. The goal's own file under `../goals/` says which results decide candidates and which optional query earns its place.

Don't call `noibu_visualize_page_visits` or `noibu_show_session_replay` unless the person asks for a heatmap or a replay. Scroll comes from `QUANTILES(MAX_SCROLL_DEPTH_RATIO)` and clicks from the click-text query.

Read the live site as [the site read](site-read.md) describes, at the level the session allows. The homepage and policy pages depend on no data, so read them alongside Batch 1 when the session can do both at once. The goal's pages come from Batch 1 (#5): read the pages the data says shoppers are on, not a fixed route.

As results arrive, keep a private list of candidates, each with the numbers behind it and the success metric it acts on. A candidate is worth carrying when it has a measured gap (segment against segment, page against its template peers, cohort against baseline) that is large, sits on meaningful volume, has a mechanism a variation could act on, and acts on the goal's metric. A best practice without a measured gap doesn't qualify. A strong gap on another metric can earn one line under `outsideGoal`.

Anything the site read shows already exists is not a candidate: free-shipping progress, a promo field behind a toggle, express pay, quick add on cards, shipping copy by the buy box, an upsell block.

With no site read, continue on data and mark every structural claim as not checked. Never skip validation silently.

**A page that could not be read removes nothing.** An error page, an "unavailable" or sold-out product, a verification or blocked page, a blank tab, or a host that isn't approved all mean "not checked". The candidate stays, with `handoff.validation` set to the level its page was actually read at and a `caveats` line. Only something the read showed can remove a candidate.

### Multi-market stores

A store on Shopify Markets, or any storefront routed by locale, serves several countries, prices and copy from one domain. Either signal is enough: the top URLs in Batch 1 #5 carry a locale prefix (`/en-gb/`, `/fr-fr/`), or the country sibling of #2 shows two or more countries each above about 10% of sessions with conversion rates that differ severalfold. Then:

- The top market by sessions is the one the tests are written for. Say so in the data line and a `caveats` line.
- Compare the market the browser was served with the top market. When they differ and a candidate depends on copy, price or layout, re-read the homepage and product page under the top market's prefix. Otherwise note the difference and carry on.
- Rows with an empty `COUNTRY_CODE` that carry more than about 10% of sessions and convert near zero are not shoppers. Exclude them from every baseline and say so in one `caveats` line.
- The create tool can't set a market or country. Write the condition in `setup.targeting` as a console follow-up ([draft creation](../create-drafts.md)), and never say a test is scoped to a market until that is done.

### Extra site stops (rare)

The site read already covers the homepage, the policy pages and the goal's pages. Read one more page only when a surviving candidate depends on a surface nobody read: the top market's storefront, search (empty state, the top query from the data), a paid landing page, or a candidate's own URL. The question is the same as before: does the variation already exist, is the "problem" really a defect, and what does the page actually contain?

The site read is at desktop size. Never make a mobile-layout claim from it; use the scroll and click data for those, and say in a `caveats` line that the mobile layout was not looked at when a test targets mobile.

## 2. Synthesis

Apply these in order.

1. **Kill** any candidate whose variation the read showed already exists on the site, or whose evidence the read or the data contradicted. Record it in `run.killed` with a plain reason a merchant can follow. Not being able to read a page is never a reason, and neither is a defect on the page (next rule).
2. **Reclassify defects.** Copy contradicting policy, verified errors, broken pages and poor web vitals are defects, not tests: a candidate whose whole change is fixing one is dropped. A defect never removes a different test on the same page. That test stays and carries the defect as a one-line `fixFirst` note.
3. **Split checkout and platform.** On a split-checkout store, kill every candidate with a checkout success metric or a change on a checkout page, and list none of them under `outsideGoal`. Then check every survivor against [platform restrictions](../platform-restrictions.md) for this store's platform.
4. **Hold to the goal.** With a chosen goal, every test uses the goal's success metric. A survivor that most directly moves another metric goes under `outsideGoal` as one line (at most two), or is dropped. Don't stretch it to the goal's metric with a weaker mechanism. For All goals, rank across every primary metric in the catalogue.
5. **Check the instrumentation under each candidate.** When the payment step is thin (Batch 1 #3 depth 3, or the #4 payment counter, under about a fifth of completed checkouts), a candidate whose evidence is a drop between checkout start and completion rests on a gap in the data. Drop it and add one `caveats` line saying the payment step is not fully tracked. Checkout conversion rate itself stays valid there; only step-level claims do not.
6. **Rank** by evidence strength × traffic exposure × plausible effect, not novelty. Aim for 3 to 6 tests. If only 2 survive, ship 2.
   - **With fewer than 2, look again before ending.** Go back through `run.killed` and restore any candidate dropped against rules 1 and 2. Then go back to the results already read for measured gaps on the goal's other pages, devices and traffic sources that were passed over for a stronger one, and carry the best of them through the same checks. This uses no new batch. A run that still has no test after this ends as "no tests" below; never pad it with a best practice that has no measured gap.
7. **Label correlation.** Self-selected cohorts (search users, email traffic) justify running a test, never assuming the gap transfers. Mark that evidence `correlational`.
8. **Express every survivor in the create screen's own fields** ([output format](../output-format.md)), with metrics from this run's catalogue. A candidate with no catalogue metric even by proxy, or an audience targeting can't select (anything beyond UTM fields, device type and country), is widened, reframed or killed here.
9. **Write each test's traffic line** (`metricVolume`): the weekly volume of the event its success metric counts, in the test's own targeting, plus the fixed clause "Noibu shows the days to a verdict at setup". The battery's "Metric volume" section has the arithmetic. Never write a day count, a sample size or an expected lift.
10. **Drafts already in Noibu.** Read the domain's tests once with `noibu_list_ab_tests`, all statuses.
    - List DRAFT tests whose success metric matches the goal's (any metric for All goals), up to 5, newest first, in `drafts[]`: id, flag key, title, what the variation changes in one plain sentence, and surface. Tests in any other status are never listed.
    - A candidate whose title matches a listed draft, or that changes the same element on the same page group, is dropped from `tests[]`. Its `why` moves to that draft's entry with `matchedCandidate`. A draft no candidate matched has `why: null`.
    - A match removes that candidate, and the next-ranked surviving candidate takes its place. When matches leave fewer than 2 tests, rule 6's second look applies: a store that already drafted the top ideas is asking what comes after them.
    - Each remaining test gets an `overlap` line when a RUNNING or PAUSED test sits on the same surface (title and status), or the site read found a third-party testing tool on the page. Otherwise `overlap` is null.
11. **Give each test its prototype hints.** `prototypeComponent` is the component that fits the change (`sticky-bar`, `move-block`, `insert-block`, `replace-copy`, else `custom`; [components](../prototype/components.md)). `prototypeViewport` is `mobile` when the targeting or the evidence is mobile, else `desktop`. These are hints for a prototype the person may ask for later. The finder builds no prototype and takes no screenshots.
12. **Never fabricate a number.** Every figure comes from a query, page or document in this run. An unmeasured baseline is "baseline shown at setup". Site facts come from the site read's record, never from how stores usually work.

## 3. Build and deliver

1. Write `page.json` as [output format](../output-format.md) describes, with `route: "find"`, in the task's output folder. After a scripted read, the unedited record `walkthrough.json` sits beside it.
2. Run `scripts/build_page.py page.json`. It validates the page and writes `candidates.json`, `report.json`, with drafts `drafts-table.md`, and with no tests `no-tests.md`. If it reports an error, fix `page.json` and run it again. Never hand-write or edit the files it writes.
3. Build the board with the command the script printed, writing it where this session shows inline visualizations from, and show it inline in the reply as [the presentation reference](../../../querying-noibu-data/references/presentation.md) describes under "Build and render". Building the file is not delivering it: the person must see the board in the reply.
4. The reply is the board shown inline, followed by the closing text the script printed, as written, and no other prose. The board opens on a plain "New opportunities" heading, shows each test's number, "What to change", "Why this test" and its buttons, and ends on one short "Notes:" line made of the first four `caveats`. Notes for the person belong in `caveats` before the build, not in chat, with the ones they most need first: a cart that could not be put back ([the cart path](../goals/cart-path.md)), the desktop-app line from [script access](../script-access.md), how the site was read. `dataLine`, `captureLine`, later `caveats` and `outsideGoal` are the run's record in `candidates.json`: the board doesn't show them, and they aren't repeated in chat. The closing text points at "the board above", so never send it without the board.

What the script prints decides the ending:

- **Tests:** the board shown inline, then the printed line. When drafts exist, its second line says how many and how to ask for them.
- **No tests:** no board. The script first asks for the second look in synthesis rule 6. If that changes nothing, send the contents of `no-tests.md` as the whole reply, as written. It says that no new test was found, lists what was checked and dropped with the reasons from `run.killed`, shows the drafts when there are any, and says what the person can do next. Never send the drafts table or the notes alone: a reply that doesn't say there are no new tests, and why, reads as a broken run.

The board is only ever the renderer's output. Never write the board's HTML yourself, and never draw a look-alike with your own buttons: a hand-made button carries no verified hash, so Create can't be checked against the test the person read. If a script reports an error in `page.json`, fix `page.json` and run it again. Never edit, copy-and-change or patch a bundled script, and never substitute one from another copy of the plugin. If `build_page.py` says the plugin install is incomplete or out of date, stop building: give the tests as plain text and tell the person the Noibu plugin needs reinstalling or updating.

When the scripts can't be run at all, or the board can't be shown, give the same tests in chat as plain text: for each, what to change, why, the success metric and the targeting. Say that the board could not be built here and that the person can ask for a test to be created by name.

The finder creates nothing in Noibu. A test is created only when the person asks ([draft creation](../create-drafts.md)).

A scheduled run ends the same way: the board, and its buttons wait for whoever opens it.

## The narrow pass (one requested test)

One described change, checked quickly.

1. **Check the platform first.** Run the described change through [platform restrictions](../platform-restrictions.md). A change that fails gets that file's answer for a requested test.
2. **Read.** The readiness reads; Batch 1's queries scoped to the change's page group and to the metric the person named, or the most direct catalogue metric for the change (ask only when two are equally direct); `noibu_list_ab_tests`; and the site read of that one page. No goal question, and no Batch 2 unless the hypothesis needs a number that is missing.
3. **Check.** If the change is already visible on the page, say so in one line, stop, and offer to find other tests. If it matches a DRAFT (same title, or the same element on the same page group), say so in one line and give that draft's link instead of writing a new test.
4. **Write** `page.json` with `route: "requested"` and one test: `origin: "user"`, a title naming the change, `what` from the request, and `why: null`. A requested test never shows data as its reason: the numbers read here go into `metricVolume` and the hypothesis only. The hypothesis states the mechanism and that the change was requested directly.
5. **Build** `page.json` with `scripts/build_page.py`, with the test's `prototypeComponent` and `prototypeViewport` set. Show no board yet.
6. **Open the prototype** of that test, as [the prototype reference](../prototype/README.md) describes for a requested test. This pass has already said its opening line, so the prototype says none.

If the prototype can't be built at all (the scripts can't run, or files can't be written), build and deliver the one-test board as above instead and say in one line that a prototype could not be built here.

The pass's first message starts with this line, as written:

> This may take a while. I'll check the change against your data and your live store, then build a prototype for you to try.

With no browser: "This may take a while. I'll check the change against your data, then build a prototype for you to try." The prototype is then composed from the store's code, or from an outline of the page.
