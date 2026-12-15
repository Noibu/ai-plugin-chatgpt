# The build ("Automate the implementation")

Read this when a build is asked for: an **Automate the implementation** click on a drafted test, a typed "implement test 2", "build the free shipping draft" or "take draft 987 live", a prototype design that was just confirmed, or a draft that was just created from the board ([draft creation](../create-drafts.md)). The last two come here for the test's summary and the question; nothing is built unless the person then picks an option.

The build takes one test from an idea to as far as the person asks: the variation code shown in the chat, a pull request, a preview on an unpublished Shopify theme, or all the way to a started test. It always asks how far to go, and it stops there.

Questions here follow the shared pick-one convention: ask by calling the session's native user-question tool when one is exposed, and then write neither the question nor its options in chat. Only when there is no such tool, or its call fails, write the question and every option with its description in chat. The question's text alone is never sent. Then wait as [runtime](../../../querying-noibu-data/references/chatgpt-runtime.md) says under "Questions": a native prompt closes when the turn ends, so the turn stays open until the answer arrives. Never pick for the person. Lines marked "as written" are fixed wording.

## What holds in every build

- **The person merges, and the person publishes.** The build never merges a pull request, never publishes a theme and never deploys.
- **A test is started only at the end of an end-to-end run**, after its code is proven live, and after the person confirms the start at that moment ([hand-off and start](handoff-and-start.md)).
- **Code is written only from the store's own source,** connected and verified as [source access](../../../querying-noibu-data/references/source-access.md) describes. Never from memory of how a theme usually looks.
- **Do only what the chosen option promised.** "Just show me the code" pushes nothing. "Prepare a pull request" builds no preview theme and starts nothing. "Preview on a Shopify theme" opens no pull request.
- **Theme files are written only to an unpublished preview theme this build made** or one the person approved for reuse. Never to the live theme.
- **Nothing is deleted without a yes for that exact thing** in this conversation.
- **Attended only.** A scheduled or unattended run never builds.
- **Native approvals stand.** When ChatGPT asks the person to approve a write, wait for it. A denial is final for that step: say what was not done and carry on with what the option still allows.

## Files to read

| File | Read when |
| --- | --- |
| [run-modes.md](run-modes.md) | The environment check is done: the test summary, the question "What would you like to automate?", reading the answer, and the next-step table after a shorter option |
| [draft-and-code.md](draft-and-code.md) | The option is known: the Noibu draft, the variation code, and showing the code |
| [pull-request.md](pull-request.md) | The option includes a pull request |
| [shopify-preview.md](shopify-preview.md) | The option includes a preview on a Shopify theme |
| [qa.md](qa.md) | The option includes QA, and again when QA was put off until after the merge |
| [handoff-and-start.md](handoff-and-start.md) | The work the option promised is done: the summary, the merge gate, proof that the code is live, and the start |
| [The SDK reference](../shared/noibu-feature-flag-sdk.md), [platforms](../shared/platforms.md), [platform restrictions](../platform-restrictions.md) | Before any code is written. If one is missing, stop and say the plugin install is incomplete; never work from memory |

## The build's folder

Everything a build makes lives in `build/<key>/` beside `page.json`, in the task's output folder. `<key>` is the test's rank or `draft-<id>`, the same key its prototype uses. Read `state.json` at the start of every turn while a build exists: what was created is on disk, never only in the conversation.

| File | Holds |
| --- | --- |
| `state.json` | `title`, `draftId`, `flagKey`, `variationKeys`, `mode`, `stage`, `source`, `shopifyApp`, `previewMethod`, `proofOfLive`, `branch`, `pr`, `patch`, `previewTheme`, `qa`, `declined`, `started` |
| `original/<path>` | Each file the change touches, exactly as the source has it |
| `changed/<path>` | The same files with the variation in them, and any new file |
| `ab-<slug>.patch`, `files.md` | Written by [`make_patch.py`](../../scripts/build/make_patch.py): the patch, and the table of files changed |

`stage` is `setup`, `asked`, `draft`, `code`, `pr`, `preview`, `qa`, `handoff`, `live`, `started` or `stopped-here`. Never save customer data here beyond the store's own code files, and never save a token.

## Entering with the test already picked

The person chose the test, so never ask them to choose it again.

1. **Find the test.** Load this conversation's `candidates.json`. A board action is matched by report id, domain id, rank, title and hash, as a Create request is ([draft creation](../create-drafts.md)). A typed request matches a ranked test by title (exact, then case-insensitive), then rank, and a draft by its id in `drafts`. A draft this conversation has never seen ("implement draft 987" with no find run): read it with `noibu_list_ab_tests`, take its arguments from the draft's own fields, and say in the hand-off that it came with no evidence. A test from another conversation is never loaded: offer a fresh find run.
2. **Check the roster.** One `noibu_list_ab_tests` call, all statuses. A RUNNING, PAUSED or STOPPED test with this title: stop and say so in one line. A DRAFT: the build adopts it.
3. **A prototype of this test that is still being edited** is confirmed as it stands first ([the prototype](../prototype/README.md), "Confirm"), so the code follows the page the person was looking at.
4. **A build of this test already under way:** one line saying where it stands, and no second build.

Then run the environment check, and after it the summary and the question in [run-modes.md](run-modes.md). Every entry gets the question. A request that says which test never says how much to automate, and words inside a quoted title never name an option.

## The environment check

Run it silently, in as few steps as it takes. Nothing is created, and no connection is offered here: a connection is offered only when the person picks the option that needs it ([run-modes.md](run-modes.md), "When the pick needs a connection"). A prototype in this conversation may have checked part of this already ([connections](../prototype/connections.md)): reuse what `state.json` there records, and never ask again for a connection the person declined. Record the result in this build's `state.json`.

1. **Platform, and whether the test can ship.** Identify the platform as [platforms](../shared/platforms.md) says, from the code when it is connected, else from Noibu's `siteType` and the site read. Check the test against [platform restrictions](../platform-restrictions.md) for that platform. A test that fails stops here, before a draft or any code exists: one plain explanation, then one question offering the nearest version that can ship, the other tests in this conversation that pass, and "Stop here for now".
2. **Checkout on another domain.** If the test measures checkout or changes a checkout page, and the find run recorded split checkout (or the company's domains show the store's own checkout host as a separate Noibu domain), stop before creating anything. Say that checkout on this store runs on that host, which Noibu tracks as a separate site, so the test could not count checkouts per version correctly. Offer the other tests and "Stop here for now".
3. **The source.** Resolve it as [source access](../../../querying-noibu-data/references/source-access.md) describes, fresh each time: a connected code host with the store's repository and branch, or the Shopify live theme through Noibu. Record which, and for a code host whether the session can write to it (create a branch, commit, open a pull request) or only read. Don't test a write by writing.
   - **No source at all:** the build can't write code. Send that reference's "not connected" response, adapted to the test (what the variation changes, and that the code needs the store's own files), and stop. Nothing is created.
4. **The Shopify app,** only on a Shopify Online Store theme: [shopify-preview.md](shopify-preview.md), "Checking the Shopify app". Record `off`, `read` or `write`.
5. **How the change can be seen before it ships,** first that applies:
   1. An unpublished preview theme through the Shopify app (`write`).
   2. A preview deployment the repository's own pipeline posts on each pull request. Decide from its configuration files ([pull-request.md](pull-request.md)); don't guess.
   3. A staging or preview address the person gives. Ask for it in the setup question below, only when QA is part of what they then pick.
   4. None: QA runs on the live store after the merge and before the start. A draft test shows the original to everyone until it is started, so this is safe; say it plainly at the merge gate.
6. **How to prove the code is live:** [platforms](../shared/platforms.md), "How to prove the code is live", with what this session has. On Shopify, reading the live theme's file through the Shopify app or through Noibu; elsewhere, opening the served file in the browser and finding the flag key; failing that, the person's own word that the deploy is live.
7. **Work that already exists.** Look for this test's earlier work: an open or closed pull request, a branch named `agent/ab-<slug>`, code that carries its flag key, a preview theme named for it. An open pull request on the same test is adopted and linked in the summary. A closed one or a stale branch is named in one line, then one question: "Rebuild fresh (Recommended)" or "Reuse that branch".

**The setup question.** Only what the check left unresolved goes to the person, in one question that names the test so they see why it is asked ("To build “<title>”, which repository holds <domain>'s storefront?"). Never ask what the code host can tell you. Nothing unresolved: no question.

## After the question

Record the option in `state.json`, then, in the same turn, start with the option's opening line ([run-modes.md](run-modes.md)) and run:

| Option | Runs |
| --- | --- |
| Launch an end-to-end test | [Draft and code](draft-and-code.md), [pull request](pull-request.md), the preview and [QA](qa.md), [hand-off](handoff-and-start.md) with the merge gate, then proof of live and the start |
| Prepare a pull request | Draft and code, pull request, hand-off with the next-step table |
| Preview on a Shopify theme | Draft and code, [the preview theme](shopify-preview.md), QA, hand-off with the next-step table |
| Just show me the code | Draft and code, shown in the chat, hand-off with the next-step table |
