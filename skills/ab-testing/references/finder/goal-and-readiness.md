# The metric catalogue, the goal question and readiness

Read this when a find run starts. [Phases](phases.md) covers everything after readiness.

Questions here follow the shared pick-one convention: ask by calling the session's native user-question tool when one is exposed, and then write neither the question nor its options in chat. Only when there is no such tool, or its call fails, write the question and every option with its description in chat. The question's text alone is never sent. Then wait as [runtime](../../../querying-noibu-data/references/chatgpt-runtime.md) says under "Questions": a native prompt closes when the turn ends, so the turn stays open until the answer arrives. Never pick for the person. Question text and option labels in this file are fixed wording.

## The metric catalogue (read from Noibu every run)

Noibu adds and retires A/B metrics, so the run never works from a fixed list. Read the catalogue from the input schema of `noibu_create_ab_test` as the session exposes it. Reading a tool's schema is not a call; the finder never calls that tool.

- **Primary metrics**: the enum of `successMetric.metric`.
- **Secondary metrics**: the enum of `secondaryMetrics[].metric`. How many are allowed is that array's `maxItems`.
- **Page-scoped metrics**: the ones the schema's `pageUrl` / `pageGroup` descriptions name (today `PAGE_VIEW_TO_URL_RATE`). Only these take a page URL or page group, and they need exactly one of the two.
- **Excluded**: `REVENUE_PER_SESSION`. The tool accepts it but the console's create screen has no option for it, so a draft made with it could not be shown or edited there. Drop it from both lists before anything else reads the catalogue. The validator rejects it whatever the schema says. Someone who asks to improve it is told in one clause that Noibu can't run a test on it yet and offered Increase checkout completes, with Average order value as a secondary metric.
- **Bounce rate** is dormant until the schema offers it. The first run in which a primary enum value contains `BOUNCE`, that code is the bounce metric, used as spelled, and [its goal file](../goals/bounce-rate.md) applies. Until then nothing about bounce rate is offered or written. If the schema doesn't list it as page-scoped, treat it as domain-wide: no pages question, no `pageUrl` or `pageGroup`.

Hold the catalogue for the whole run. Every goal offered, every metric written and every `createInput` comes from it. Write a code exactly as the enum spells it. Record it in `page.json` as `catalogue` with `source: "schema"` ([output format](../output-format.md)).

If the schema can't be read, use the last-known catalogue in [draft creation](../create-drafts.md), record `source: "fallback"`, and add one `caveats` line saying the metric list could not be confirmed against Noibu.

Labels: a known code uses its label from the table in [output format](../output-format.md). A code that table doesn't list is new: build its label from the enum value in plain words and, when the schema describes it, from that description. A code in that table that has left the catalogue is retired: never offer or write it. A goal is "Increase <label>" unless lower is better (bounce rate, or a new code whose description says decrease): those are "Reduce <label>".

## The goal question

Ask what the person wants to move before pulling data. The goal decides which gaps count, which success metric every test uses, and which pages are read.

- **Question:** "What do you want these tests to improve?"
- **Goals, in this order:** each primary metric that is not page-scoped, as "Increase <label>" (today "Increase add to cart rate" and "Increase checkout completes" for `CHECKOUT_CONVERSION_RATE`); then "Increase checkout starts" and "Increase page views", which both come from the page-scoped metric; then "Reduce bounce rate" once the catalogue has a bounce metric; then any newer primary metric.
- **Last option:** "Not sure / show me everything", which is "All goals": rank across every primary metric.
- Options are labels only. If the question tool limits how many options it takes, offer the first ones and say in the question text which goals can be typed instead.
- A metric the catalogue lists only as secondary (today Average order value) is never a goal, because the create tool rejects it as a success metric. Offer Increase checkout completes with it as a secondary metric, and say so in one clause.
- A split-checkout store has no checkout goals (see readiness).

Only two answers need a second question, "Which pages?":

- Increase page views: "Product pages" · "Collection pages" · "A specific page".
- Reduce bounce rate, when page-scoped: "Homepage" · "Product pages" · "Collection pages" · "A specific page".

Use the domain's own page group names where they differ. A typed URL is that specific page. "A specific page" without a URL gets one follow-up asking for it.

Reading the answer:

- A label, or typed text naming a catalogue metric, is that goal. "Everything", "all" or "not sure" is All goals.
- Typed text that describes a change ("test a sticky add to cart button") is a request for a specific test: switch to that route with the change in hand.
- No answer, or one that matches nothing: list the labels in one short line, ask for one, and wait.

Skip the question when the request already states a goal whose metric is in the catalogue: "get more people into checkout" is checkout starts; "our add to cart rate is bad" is add to cart rate; "more traffic to our collection pages" is page views on collection pages, with no follow-up; "raise basket size" names an excluded or secondary-only metric, so offer checkout completes as above. "What should we test" with no metric is a reason to ask.

In a scheduled or unattended run nobody can answer. Use the goal the schedule was set up with; with none, use All goals and say so in a `caveats` line.

A checkout-completes goal on a domain whose completion counters are zero (battery check #4) can't be measured. Say so in a `caveats` line and write the tests against checkout starts (Viewed page: page group Checkout).

## Script access, before the long work

Once the goal is known (and its pages, when asked), and before the opening line, check whether the session's browser can run a script on the store, and ask once when it can't: [script access](../script-access.md). In a scheduled run, skip this. With no browser there is nothing to ask: that reference's "With no browser at all" says what to note instead.

## The opening line

The first message after the goal is known (and its pages, when asked) starts with this line, as written, and says nothing else:

> This may take a while. I'll analyze your Noibu data, check the ideas against your live store, then show you the ranked tests.

When the session has no browser, or the run is scheduled: "This may take a while. I'll analyze your Noibu data, then show you the ranked tests." Say it once per run. Name no duration.

During the run, don't narrate, summarize between steps or paste query results. Speak only for a question, a blocker, or a readiness stop.

## Readiness

Default window: the last 30 full days. Make the four readiness reads in [the query battery](../noibu-query-battery.md) ("Readiness") together: the data connection check, sessions by funnel depth over the window, the company's other domains, and the business context. Decide from them before anything else runs.

- **Not receiving data, or fewer than about 1,000 sessions in the window: stop.** One sentence: the domain has no traffic to analyze. When a sibling domain in the result does carry sessions (a `www.` twin, a storefront next to a `checkout.` host), name it and offer to run against it. Build nothing.
- **Every session at funnel depth null** (no add-to-cart or checkout events in the window): add to cart rate and checkout conversion rate can't be measured here. For a page-views goal or All goals, continue with page-view metrics only. For an add-to-cart or checkout goal, ask once whether to switch to a page-view goal (Product, Collection, the Checkout page group, or a URL) or stop; when nobody can answer, continue with page-view goals. Either way add one `caveats` line saying cart and checkout events are not instrumented and that fixing that comes before any cart or checkout test.
- **Thin traffic** (under about 15,000 sessions in 30 days): continue, widen the window to 90 days, and add one `caveats` line saying traffic is thin and the window was widened. Noibu's days-to-verdict estimate at setup is the final word; don't pre-empt it with a number.
- **A sibling with more traffic** than the domain asked for: say so in the data line.
- **Split checkout.** A sibling whose host is the store's own checkout host (`checkout.`, `secure.` or `pay.` on the same root domain), or business context saying checkout runs on another domain, marks the store as split-checkout. Sessions don't carry across Noibu domains, so a test assigned on the storefront is not on the checkout session and a checkout metric measured on the storefront undercounts or reads zero. Then:
  1. Say this, as written: "Checkout on this store runs on <sibling host>, which Noibu tracks as a separate site, so checkout goals and checkout tests are switched off for this run; support for split-domain stores is coming."
  2. Switch checkout off: no checkout goal, no checkout success metric (Checkout conversion rate, Viewed page: page group Checkout, or a checkout URL), no test whose change sits on a checkout page, and no checkout-entry read. If the goal was a checkout goal, ask once for another: "Increase add to cart rate (Recommended)" · "Increase page views" · "Stop here". When nobody can answer, use Increase add to cart rate and say so in a `caveats` line. All goals continues across add to cart rate and page-view metrics.
  3. Record it: the data line says "checkout runs on <sibling host>; checkout goals are off for split-domain stores for now", one `caveats` line repeats why, and `run.readiness.splitCheckout` carries `{"checkoutDomain": "<sibling host>", "checkoutDomainId": "<its UUID>"}`.
- **No business context:** nothing changes in the run. One `caveats` line says none is saved and that adding it sharpens the wording. When context exists, read its brand voice before writing any `what`, `why`, hypothesis or variation name, and use the facts it states (shipping thresholds, promotions, audiences) as leads the site read can confirm, never as a substitute for it.

A run that passes readiness goes straight on to [the phases](phases.md).
