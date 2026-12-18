# Output format: `page.json` and the hand-off

The run writes one file, `page.json`. `scripts/build_page.py` validates it and derives the rest:

| File | What it is |
| --- | --- |
| `candidates.json` | The hand-off, schema `noibu.ab-candidates/3`: every test with its exact create arguments, evidence and site facts. The board and the Create button read it. |
| `report.json` | The board's identity (report id, domain, window, summary, whether Create and Preview are available), for the shared board renderer. |
| `drafts-table.md` | The "Already drafted in Noibu" table, written only when `drafts` has entries. Sent only when the person asks for the drafts. |
| `no-tests.md` | The whole reply of a run with no tests, written only then: that no new test was found, what was dropped and why (from `run.killed`), the drafts table when there are drafts, and what to do next. |

Rules for all of them:

- Write `page.json` in the task's output folder, never in the skill folder.
- Never hand-write or edit a derived file. Change `page.json` and build again. The same `page.json` always gives the same files, so a rebuild after a draft id or a prototype link is recorded keeps the report identity and the hashes the board's buttons carry.
- An invalid `page.json` writes nothing and prints the reason.
- `python3 scripts/build_page.py --example` prints a small valid `page.json` to start from.
- All strings are plain text. Null means "not measured" or "not checked"; it is never zero and never an empty list.

## `page.json` fields

Top level:

| Field | Content |
| --- | --- |
| `reportId` | Required. Lowercase letters, digits and hyphens, unique to this run: `ab-<domain with hyphens>-<date>`. It never changes after the first build |
| `generatedAt` | Required. When the run finished its reads, ISO 8601 with a timezone. It never changes after the first build |
| `domain`, `domainId` | The resolved domain name and UUID |
| `route` | `"find"`, or `"requested"` for the narrow pass |
| `goal` | The goal as the person chose it ("Increase add to cart rate"), or "All goals" |
| `successMetricLabel` | The goal's metric label; omit for "All goals" |
| `catalogue` | This run's metric catalogue: `{source: "schema" or "fallback", success: [codes], secondary: [codes], maxSecondary, pageScoped: [codes]}` |
| `dataLine` | "Noibu, <window> (<N> days, about <sessions> sessions, <mobile share>)", plus one clause when it applies: the market the tests are written for, "checkout is tracked on <sibling domain>", or the split-checkout clause. The run's record: the board does not show it |
| `captureLine` | How the live site was checked: "Live-site check <date>, read by script at desktop size, <country> storefront (<currency>)", "..., viewed in a browser at desktop size, ...", or "Live site not checked: no browser in this session". The run's record: the board does not show it |
| `caveats` | Short notes, one line each, only when they apply (list below). The board shows the first four as one short "Notes:" line under the tests, so put the ones the person most needs first. All of them stay in `candidates.json` as the run's record, used to answer the person's questions |
| `createAvailable` | `false` when the session has no `noibu_create_ab_test` tool, so the board shows no Create button. Omit otherwise |
| `buildAvailable` | `false` only when a build could never run here (a scheduled or unattended run), so a drafted test shows no Automate the implementation button. Omit otherwise |
| `previewAvailable` | `false` only when the session cannot run the skill's scripts or write files, so no prototype could be built and the board shows no Preview test button. Omit otherwise |
| `timezone` | Optional IANA timezone, used to pre-fill the schedule form |
| `tests` | The ranked tests, 3 to 6 (2 if only 2 survived; exactly 1 on the narrow pass) |
| `drafts` | The domain's DRAFT tests that fit the goal: `[{draftId, flagKey, title, what, why, successMetric, surface, matchedCandidate}]`, plus `design` once a draft's prototype has been confirmed. `why` only when a candidate matched |
| `outsideGoal` | At most 2 one-line candidates that survived validation but act on another metric; omit for "All goals". Kept in `candidates.json`; the board does not show them |
| `run` | Not shown; carried into `candidates.json`. See below |

`caveats` lines, each only when it applies: how the site was read, or that it wasn't; that the site was viewed and not read by script; with no browser in an attended run, the desktop-app line from [script access](script-access.md), as written; that one item was added to the cart and the cart was restored (or what could not be restored); the goal defaulted to "All goals" or was switched; thin traffic and the widened window; several markets, tests written for the top one; a localized storefront most traffic doesn't see; the page was read on an unpublished preview theme; cart or checkout events not instrumented; the payment step not fully tracked; the blank-country exclusion; a third-party testing tool on the page; the mobile layout was not looked at; no business context saved; the metric list could not be confirmed; and a [focused run](finder/focus.md)'s notes (the focus page had no traffic or could not be read, its problem is a defect, the focus moved to a page the store can change, or no test for it passed). Nothing else about how many candidates were removed: those go in `run.killed`.

`run`:

| Field | Content |
| --- | --- |
| `window` | Required: `{start, end, label, days, sessions, mobileShare}`. `start` and `end` are ISO 8601 with a timezone; `label` is how the board shows the window ("Nov 9 to Dec 8, 2026") |
| `siteRead` | Required: `{level, viewport, readAt, storefront, surfaces, cartState, couldNotComplete, previewBar}`, plus `scriptAccess` (`"on"`, `"declined"` or `"unavailable"`) once [script access](script-access.md) has been checked. `level` is `"scripted"`, `"snapshot"` or `"none"` ([site read](finder/site-read.md)); `readAt` is required unless the level is `"none"`. After a scripted read, the build fills `surfaces`, `cartState`, `couldNotComplete`, `storefront` and `previewBar` from `walkthrough.json` when they are absent |
| `readiness` | `{receivingData, funnelInstrumented, paymentStepTracked, businessContext, thinTraffic, splitCheckout?}` |
| `market` | `{multiMarket, writtenFor}` |
| `testingTools` | Third-party testing tools found on the page: a list (empty when checked and none found), or `null` when not checked. Omit after a scripted read; the build takes it from the record |
| `platform`, `companyId`, `siblings`, `existingTests` | As read |
| `killed` | `[{idea, reason}]` for every candidate validation removed. Both are plain sentences a merchant can read: a run with no tests shows them to the person. A removed candidate goes here, never in `caveats` |

Per test:

| Field | Content |
| --- | --- |
| `surface` | The URL path or paths the test lives on |
| `variationName` | B's short noun phrase ("Add to cart button on cards") |
| `what` | One or two plain sentences: the change a shopper would notice |
| `why` | **At most two sentences and about 45 words**: the measured problem with at most 3 numbers, plus what the live site showed. Correlational evidence is labeled in one clause. The board shows it under "Why this test", so it must stand alone and lead with the store's own numbers. `null` for a requested test |
| `origin` | `"finder"`, or `"user"` for a requested test |
| `setup` | The six fields as the create screen shows them (rules below): `title`, `hypothesis`, `successMetric` (label plus baseline in parentheses), `secondaryMetrics`, `targeting`, `variations` |
| `metricVolume` | One line: the measured weekly volume of the event the success metric counts, in this test's targeting, plus "Noibu shows the days to a verdict at setup". Never a day count, sample size or lift |
| `overlap` | One line when it applies: a RUNNING, PAUSED or DRAFT Noibu test on the same surface (title and status), or a third-party testing tool on the page. `null` when checked and nothing applies |
| `devNotes` | 1 to 3 sentences per lettered variation: page, element or block, what changes |
| `fixFirst` | One line when a verified defect sits inside the test's surface; otherwise `null` |
| `createInput` | The exact `noibu_create_ab_test` arguments for this test, minus `domainId` and the call metadata ([draft creation](create-drafts.md) has the mapping). The test's title and hypothesis are read from here; `setup.title` and `setup.hypothesis` must equal them |
| `draftId`, `flagKey` | `null` at first; written after the test is created, followed by a rebuild |
| `prototypeComponent` | The component the prototype starts from: `sticky-bar`, `move-block`, `insert-block`, `replace-copy`, or `custom` for anything else ([components](prototype/components.md)). Every test gets one |
| `prototypeViewport` | `"mobile"` when the test's targeting or its evidence is mobile, otherwise `"desktop"`. It decides the frame the prototype is shown in. Left out, the build uses mobile for a mobile-only test and desktop otherwise |
| `design` | `null` at first. Written when the person confirms a prototype's design ([the prototype](prototype/README.md), "Confirm"); the build copies it onto the variation in `candidates.json`. Followed by a rebuild. A prototype is a file and has no address, so nothing else about it is recorded here |
| `handoff` | Not shown; carried into `candidates.json`. See below |

`handoff`:

| Field | Content |
| --- | --- |
| `evidence` | The figures behind `why`: `[{claim, numbers, source, correlational}]`. `numbers` is an object of named figures and `source` names the battery query. Required for a finder test; a requested test may have none |
| `validation` | How this test's page was checked, when lower than the run's level: `"snapshot"` or `"none"`. Omit to use the run's level |
| `surfaceTemplate` | `home`, `collection`, `product`, `cart` or `checkout`. Inferred from `surface` when absent. After a scripted read it picks which script's selectors and facts the test inherits |
| `siteFacts` | After a viewed read: `[{<fact>: <what was seen>, source: "<the page and how it was seen>"}]`, each with its `source`. After a scripted read, omit it: the build copies the facts from the record |
| `selectors` | Only after a scripted read: extra recorded selectors the scripts did not capture. A test whose page was not read by script carries no selectors, and the build rejects one that does |
| `dormantNative` | Only after a scripted read: a component that is in the page but never visible, with its selector and what it is |
| `consoleFollowUps` | What the create tool can't set, one line each ("Location is United Kingdom, set in the console") |

## What `candidates.json` adds

The build copies the fields above into schema `noibu.ab-candidates/3` and adds, per test: `rank` (the order in `tests`), `title`, `hypothesis` and `successMetric` (read from `createInput`), `validation.level`, `surfaceTemplate`, and `variations` (the create arguments' variations, with `devNotes` and `selectors` on the one that is not the control). Each test's `createInput` is identical to `page.json`'s, and its SHA-256 is what a Create button carries.

The validator (`scripts/validate_candidates.py`) enforces: a timezone-aware window and timestamps; metric codes from the catalogue, never an excluded one; exactly one of `pageUrl` or `pageGroup` on a page-scoped metric; at least two variations with one control and splits that total 100; only the create arguments the mapping lists; no test validated beyond the run's site read; selectors only after a scripted read; evidence and `why` on every finder test. It still accepts the older `noibu.ab-candidates/2` file from boards made before this skill replaced `ab-test-opportunity-finder`.

## Voice

Write for a busy merchant scanning on a phone. Short sentences. Plain
words. One idea per sentence. Say "shoppers" not "sessions" where the
meaning survives. Never use em dashes: use colons, commas, periods, or
parentheses. No hype adjectives, no pitch framing. At most 3 numbers per
test in `why`; pick the ones that carry the argument. Every number must
come from this run's queries, pages, or documents. A baseline you measured
is "about X%" (the battery derives it from session funnel depth and the
product's own definition may differ, so the setup screen's figure wins);
one you did not measure is "baseline shown at setup".

## Field-by-field rules (the `setup` block and `createInput`)

### Title

Name the change, not the metric. About 30 to 45 characters so it scans in
the tests list, and it must still make sense months later. The backend
derives the test's flag key from it, and a title already used on the
domain is rejected, so never reuse one.

### Hypothesis

Match the shape of the field's own example ("Moving the add to cart button
higher on the PDP will increase add to cart rate."). One sentence:
mechanism → expected direction → the success metric.

### Success metric

Exactly one, and it must be the metric the variant acts on most directly,
not the most impressive one. When the user chose a goal, every test uses
that goal's metric: the goal was the brief, and a test whose most direct
metric is something else does not answer it (it can be one line in
`outsideGoal` instead).

The supported success metrics are this run's catalogue
([goal and readiness](finder/goal-and-readiness.md), "The metric catalogue"); a
metric the catalogue offers only as secondary is never a success metric.
Write the label the way the setup screen shows it:

| Write this label | Use when the variant directly drives... |
| --- | --- |
| Add to cart rate | adding a product to the cart |
| Checkout conversion rate | completing a purchase |
| Viewed page: \<URL\> | reaching one specific page (a landing page, the checkout URL, a sale page) |
| Viewed page: page group \<name\> | reaching any page in a Noibu page group (product pages, collection pages, checkout, cart) |
| Bounce rate on page: \<URL\> | (only once the catalogue has a bounce metric) keeping shoppers who land on one page from leaving without a second page view. Lower is better: hypotheses say "will reduce bounce rate on …" |
| Bounce rate on page: page group \<name\> | (same) the same for every landing page in a page group (product pages, collection pages) |

So "more checkout starts" is `Viewed page: page group Checkout` (or the
checkout URL when the domain has no Checkout group), "more product page
views" is `Viewed page: page group Product`, and "more collection views" is
`Viewed page: page group Collection`. Use the page group names exactly as
the domain's data reports them (Batch 1 query #8 lists them); if the
domain has no page groups, fall back to the URL form with the path the
site read recorded. Average order value ("Average order value") is a
secondary metric only while the catalogue lists it only as secondary.
Secondary metrics go up to the catalogue's `maxItems`, each from its
secondary list. Do not use metrics outside the catalogue (no revenue per session, which the console can't show; no bounce rate until the catalogue has it; no exit rate, scroll depth, email capture, or per-step
completion rates). If a test's natural KPI is unsupported, choose the nearest
supported metric and, at most, note in one clause what the test
consequently does not measure.

If checkout completion is not instrumented on the domain (Batch 1 check
#4), do not use Checkout conversion rate; use `Viewed page: page group
Checkout` (or the checkout URL) and say in one clause that the test
measures reaching checkout, not buying.

### Secondary metrics

Up to 3. They give directional context and never decide the winner, so pick
the ones that would catch a side effect of this specific variant (a cart
change that might depress order size: Average order value; a routing change
that might just shuffle traffic: Viewed page on the destination). "None" is
a fine value; do not pad.

### Targeting

Only write conditions the product can express: UTM campaign, UTM medium,
UTM source, UTM term, UTM content, device type (Mobile, which includes
tablets, or Desktop), and location (country, set in the console).
Conditions combine with "and". Example: "UTM medium is email and device
type is Mobile". If the evidence is not segment-specific, write "Everyone
(skip this section)": targeting narrows traffic, and less traffic means a
longer wait for a verdict, so recommend a condition only when the measured
gap lives in that segment. If a candidate's natural audience cannot be
expressed with these conditions (returning customers, cart value bands,
logged-in state), either widen it to everyone and note the dilution in one
clause, or drop the candidate; do not invent targeting the setup screen
does not offer. On a multi-market store, write the market as a location
condition to be added in the console after creation ("Location is United
Kingdom, set in the console"), and keep `createInput` free of it. (Custom attributes registered through the SDK can extend
targeting, but that is dev work, not a setup-screen option; if a test
genuinely needs one, say so in dev notes, not in Targeting.)

### Variations

Variation A is always "Original" and is the control; never rename it. Name
B (and C at most: more variants split traffic thinner and stretch the
verdict) with a short noun phrase describing the experience, because that
name is what the results page, the verdict banner, and the SDK's flag value
will carry ("Button above info box", not "Variant B"). Default to "split
equally"; recommend an uneven split only with a stated reason.

### Dev notes

Noibu owns the split, targeting, and metrics; the store's own code decides
what each variation renders, by reading the assignment from Noibu's SDK
(the pattern is in [the SDK reference](shared/noibu-feature-flag-sdk.md)),
so a developer is in the loop on every
test and the variation code must be live before the test starts. These
notes are the one to three sentences per lettered variation that tell that
developer what to build: the page, the element or block, and what changes.
Concrete enough to start from ("PDP: move the whole add-ons block after the
trust badges block in the product info column"), never actual code, and
never instructions for A (the control renders the current experience by
definition). Name the block to move, not the inner element. Selectors are
welcome only after a scripted read recorded them; never invent one. End
with the one sentence [platform restrictions](platform-restrictions.md)
asks for: how the merchant ships it and what the merged code touches.

### Fix first

Omit when there is nothing verified to fix. When a verified defect (error,
broken element, copy contradicting policy, poor vitals) sits inside a
test's surface, one line: what to fix and why it would otherwise pollute
the test's result.

## Guardrails and results framing

Guardrails are fixed and automatic in the product: error rate, P95 LCP,
sample ratio mismatch. They warn; they never block. Do not present ordinary
metrics as "guardrails" and do not invent per-test guardrails. Results in
the product are Bayesian ("chance to win", verdict banners); do not explain
this anywhere and do not fabricate expected lifts, run durations, or
power calculations. No confidence ratings, no sizing, no duration
estimates: the product computes "About N days to reach a verdict" from the
real traffic at setup. The one traffic figure a test carries is
`metricVolume`: the measured weekly count of the success metric's event,
which is a fact from this run's queries, not a projection.

## Ranking

Order by evidence strength × traffic exposure × plausible effect, not
novelty. Aim for 3 to 6 tests.
