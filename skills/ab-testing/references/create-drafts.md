# Creating a test in Noibu

A test is created only because the person asked: a **Create A/B test in Noibu** click on the board, or the same request typed ("create test 2", "create the quick add test"). A find run creates nothing. What gets created is a DRAFT: it serves no traffic and stays fully editable. Starting it is a separate request, after the variation code is live.

What the run owns is a correct `createInput` per test in `page.json`, matching its `setup` block. The board shows the metric, targeting and variations from `createInput`, so what the person reads is what the call sends.

## Mapping a setup block to `createInput`

The setup block is written in the create screen's vocabulary, so each field maps directly. `domainId` and the call metadata are added by the create call; everything else goes in `createInput` exactly as the tool takes it.

Metric codes come from the run's catalogue ([goal and readiness](finder/goal-and-readiness.md)), as spelled. A page URL or page group goes only on a page-scoped metric, and exactly one of the two. The secondary list never exceeds the catalogue's limit. A catalogue metric with no row below maps to `{metric: "<CODE>"}`, plus `pageUrl` or `pageGroup` only when page-scoped. Before writing `page.json`, check every metric against the catalogue; rewrite or drop a test whose metric isn't in it.

The metric rows below are the **last-known catalogue (December 2026)**: primary `ADD_TO_CART_RATE`, `CHECKOUT_CONVERSION_RATE`, `PAGE_VIEW_TO_URL_RATE`; secondary the same plus `AVERAGE_ORDER_VALUE`, up to 3. The tool also offers `REVENUE_PER_SESSION`; it is excluded and never used. Use this list as the catalogue only when the schema could not be read, with `catalogue.source: "fallback"` and the `caveats` line that goes with it.

| Setup block field | `createInput` |
| --- | --- |
| Title | `title` (verbatim; the backend derives the flag key from it) |
| Hypothesis | `hypothesis` (verbatim) |
| Success metric: Add to cart rate | `successMetric: {metric: "ADD_TO_CART_RATE"}` |
| Success metric: Checkout conversion rate | `successMetric: {metric: "CHECKOUT_CONVERSION_RATE"}` |
| Success metric: Viewed page: \<URL\> | `successMetric: {metric: "PAGE_VIEW_TO_URL_RATE", pageUrl: "<URL>"}` (exact page URL) |
| Success metric: Viewed page: page group \<name\> | `successMetric: {metric: "PAGE_VIEW_TO_URL_RATE", pageGroup: "<name>"}` (name exactly as battery query #8 listed it) |
| Success metric: Bounce rate on page: \<URL\> | `successMetric: {metric: "<bounce code>", pageUrl: "<URL>"}`; the code is the catalogue's bounce enum value, verbatim. Only once the catalogue has one |
| Success metric: Bounce rate on page: page group \<name\> | `successMetric: {metric: "<bounce code>", pageGroup: "<name>"}` (page group name as battery query #8 listed it). If the schema doesn't list the bounce code as page-scoped, `{metric: "<bounce code>"}` only |
| Secondary metrics (up to 3) | `secondaryMetrics`: same mapping, plus Average order value → `{metric: "AVERAGE_ORDER_VALUE"}`; "None" → omit |
| Targeting: device type is Mobile / Desktop | `deviceTypes: ["mobile"]` / `["other"]` (no "desktop" value exists; "other" is what the console shows as Desktop) |
| Targeting: UTM \<parameter\> is \<value\> | `utmConditions: [{parameter: "utm_<parameter>", values: ["<value>"]}]`, one entry per condition (ANDed, matching the block's "and") |
| Targeting: location (country) | not supported by the tool: leave it out of `createInput` and say in `setup.targeting` that the country condition is added in the console after creation |
| Targeting: Everyone (skip this section) | omit `deviceTypes` and `utmConditions` |
| Variations: A: Original (control) · B: \<name\>, split equally | `variations: [{name: "Original", isControl: true, trafficSplit: 50}, {name: "<B name>", isControl: false, trafficSplit: 50}]` (three-way: 34/33/33); explicit percentages carry over as written |

The control is always the current experience: `isControl: true` goes on "Original" and nowhere else. Splits total 100. Variation names become the flag values the SDK serves, so `setup` and `createInput` use the same names.

`createInput` holds only `title`, `hypothesis`, `successMetric`, `secondaryMetrics`, `deviceTypes`, `utmConditions` and `variations`. The tool's schema also has an optional location field whose shape this skill does not guess; leave it unset. Anything the tool can't set goes in `handoff.consoleFollowUps`.

## Answering a Create request

A click is the person's decision on a test they read. Act on it without re-asking, re-ranking or re-validating the idea. The checks below are about creating the right object once.

1. **Find the test.** Load this conversation's `candidates.json`. Match the action's report id, domain, window, rank and title; a typed request matches by title (exact, then case-insensitive), then rank. Recompute the SHA-256 of that test's `createInput` (sorted keys, compact separators, UTF-8) and compare it with the hash the button carried. If the file is missing or anything differs, say the board is out of date and offer to run the finder again. Never rebuild the arguments from memory.
2. **Validate.** Run `scripts/validate_candidates.py candidates.json`. Check every metric code in `createInput` against the create tool's current schema. A code the schema no longer accepts is a reason to stop and say which, never to substitute.
3. **Check the roster.** Read `noibu_list_ab_tests` for the domain. A test with this title that is RUNNING, PAUSED or STOPPED: stop and say so in one line. A DRAFT with this title: it already exists, so use its id and key and create nothing.
4. **Create.** Call `noibu_create_ab_test` with `createInput` exactly as the file has it, plus the resolved `domainId` and the call metadata (`skillStep: "create-test"`). Never call the update or lifecycle tools as part of this.
5. **After a timeout or an unclear result,** read the roster again before retrying. A duplicate draft is possible; never create a second one to obtain a link.
6. **Record it.** Write the returned numeric id and flag key into that test's `draftId` and `flagKey` in `page.json`, run `build_page.py` again, rebuild the board and show it inline in the reply. The test now shows **Open draft in Noibu** in place of the button, and the other tests keep their buttons with unchanged hashes.
7. **Reply** with the rebuilt board and one short line: the test is a draft in Noibu, with its link, and its variation code must be live before it is started. The link follows [console links](../../querying-noibu-data/references/console-urls.md): a canonical URL the tool returned, else the documented route from the domain UUID and the numeric id. When only a key came back, look that key up in the roster. Never build a link from a rank or a title.

If the create call fails, say what failed in one line and leave the board as it was. A second Create on a test that is already a draft gives its link again and creates nothing.

Why the reminder matters: shoppers assigned to a variation whose code is not live see the control while being counted against the variation, and that data can't be repaired.

## A test that has a prototype

- **Create typed while a prototype is open** ("create the test in Noibu", "make it a draft") follows the steps above for that test. The reply is the rebuilt board and the one line. The prototype stays open and keeps its state.
- **A confirmed design can change what Create sends.** Confirming a prototype may rename variation B, and that changes `createInput` and so the hash the board's buttons carry. The confirm step rebuilds `page.json`; always create from the rebuilt `candidates.json`. A click on a board made before the confirm no longer matches: say the design changed since that board, show the rebuilt board, and wait for a click on it.
- **A draft that already exists** is never edited to match a later design. Say that the draft's variation is still named as it was created, and that renaming it is a separate request.
- Creating a draft never publishes, republishes or changes a prototype, and building a prototype never creates a draft.

## Showing the drafts

When the person asks for the drafts ("show the drafts", "which tests are drafted?", "what's already in Noibu?"), send the contents of `drafts-table.md` as the whole reply, as written: no words added, no row left out. Each row links the draft in Noibu. A request that names a draft outright is answered about that draft without showing the table first.

## What this skill does not do yet

Starting, pausing or stopping a test, editing a draft, writing variation code and previewing variation code on the store are separate requests, and none of them happens as a side effect of creating a draft. A stopped test can't be resumed. When someone asks for variation code, follow [source access](../../querying-noibu-data/references/source-access.md): code is written only from the store's connected and verified source, using [the SDK reference](shared/noibu-feature-flag-sdk.md) and [the platform notes](shared/platforms.md).
