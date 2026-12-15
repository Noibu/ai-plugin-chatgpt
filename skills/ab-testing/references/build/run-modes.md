# What to automate: the summary, the question and the next steps

Read this when a build's environment check is done, and again whenever a shorter option finishes. A build is entered by an **Automate the implementation** click, a typed build request, a prototype design that was just confirmed, or a draft that was just created from the board: all four get the summary and the question, and none of them shows the board again.

**Every build asks what to automate.** The test summary, then the question, whichever way the build was asked for. No request is read as the end-to-end run by default. The question is skipped only when a typed request already names an option by one of the phrases in "Reading the answer".

## The four options

An option is how much of the work the person asks for before control comes back to them. Every option starts the same way: the Noibu draft, then the variation code. They differ in what happens after the code exists.

| Mode | Label | Stops at | Creates |
| --- | --- | --- | --- |
| `full` | Launch an end-to-end test | The merge gate, then the start | Draft, branch, pull request, preview, a running test |
| `pr` | Prepare a pull request | Right after the pull request is open | Draft, branch, pull request |
| `theme` | Preview on a Shopify theme | After QA on the unpublished theme | Draft, a preview theme |
| `preview` | Just show me the code | After the code is shown | Draft, a patch file |

The draft is created in every option because the flag key and the variation names come from it, and the code can't be exact without them. A draft is invisible to shoppers. Nothing else is created until the option says so.

The summary, the question and the next-step table speak the merchant's language. They never name a code host, a connector, a branch, a repository, a preview method or a tool. A developer finds those in the hand-off and in the pull request. Say "pull request" even where the host calls it a merge request, and switch to the host's word only when talking about a specific one.

## Which options appear

Order is fixed: end-to-end, pull request, theme, code. Drop the ones that don't apply. Never reorder.

- **Launch an end-to-end test**, **Prepare a pull request** and **Just show me the code** always appear.
- **Preview on a Shopify theme** appears when the store runs on a Shopify Online Store theme, whether or not the Shopify app is connected.

An option appears even when the piece it needs is missing. The gap is handled when the person picks it ("When the pick needs a connection"), because then it answers something they just asked for. Nothing in the question mentions the gap.

## The test summary

Plain chat text, not a card: it asks nothing. One two-column table and nothing else: no heading above it, no intro sentence, no source line under it. Every value comes from the test's entry in `candidates.json`, the environment check and the Noibu draft. Never type a number from memory. Drop a row marked "only when present" when it has nothing to show.

```markdown
| | <Test title> |
|---|---|
| **Store** | <domain> |
| **Change** | <One sentence: what changes for variation B.> |
| **Why** | <One sentence, with at most two numbers from the evidence.> (only when present: a requested test has none) |
| **Where** | <the page type, for example Collection pages> |
| **Targeting** | <for example Mobile, all countries> |
| **Success metric** | <the metric's label> |
| **Volume** | <the test's traffic line> |
| **Overlap** | <the overlap line> (only when present) |
| **Fix first** | <the fix-first line> (only when present) |
| **Design** | Prototype version <n>, confirmed (only when a prototype was confirmed) |
| **A/B test in Noibu** | [Draft <id>](<its console link>), or "Not created yet" |
| **Open pull request** | [#<n>](<its link>) on the same idea (only when the check found one) |
```

The header row is the test itself: the first cell empty, the title in the second. Every cell is one line; escape a pipe inside a value. The draft's link follows [console links](../../../querying-noibu-data/references/console-urls.md).

## The question

Asked right after the summary, with nothing between them. Question text, as written: "What would you like to automate?" When a prototype design was confirmed on the way into this build: "Design confirmed. What would you like to automate?" When the draft was just created by a Create request: "Draft created. What would you like to automate?"

Options, in this order, labels and descriptions as written:

| Label | Description |
| --- | --- |
| Launch an end-to-end test | Open a pull request on my code repository, check preview. Once merged, confirm it's live and start test. |
| Prepare a pull request | Open a pull request on my code repository. |
| Preview on a Shopify theme | Build an unpublished copy of my live theme with the change and check it. Shoppers never see it. |
| Just show me the code | Nothing is pushed or published, I show the code here. |

Nothing is added to a label or a description: no host, no "(Recommended)", no note about the draft. Don't start any work before the question is answered. If it comes back empty, send one short message listing the options and wait.

The same question, without the summary, answers "what are my options?" at any other point of a build.

## Reading the answer

Match a label, a next-step row, or a paraphrase:

- "launch an end-to-end test", "end to end", "all the way", "merge and start" → `full`
- "prepare a pull request", "pull request only", "just the PR", "open a PR" → `pr`
- "preview on a Shopify theme", "theme preview", "preview theme" → `theme`
- "just show me the code", "show me the code", "just the diff" → `preview`

"Build it", "implement test 2", "take it live" and a click on **Automate the implementation** name no option: they get the question.

"Not now", "nothing", "that's all", or a question the person closes: build nothing. Reply in one line with what exists (the confirmed design, the draft and its link), that a draft's variation code must be live before the test is started, and that "implement <title>" picks it up later.

A reply that changes the test ("make it the whole card, not just the button") is an edit: apply it to `page.json`, rebuild, say which fields changed, and show the summary and the question again. A reply that names another test starts over with that test. After a prototype confirm, a design edit or "keep editing" goes back to [the prototype](../prototype/README.md).

### The opening line

The message that starts the work begins with the option's line, as written, once per build. It names no duration.

| Mode | Opening line |
| --- | --- |
| `full` | This may take a while. I'll write the variation code, open a pull request, then check it on a preview before handing it to you to review and merge. |
| `pr` | This may take a while. I'll write the variation code and open a pull request for you to review. |
| `theme` | This may take a while. I'll write the variation code, put it on an unpublished preview theme, then check it. |
| `preview` | This may take a while. I'll write the variation code and show it to you here. Nothing is pushed or published. |

A continue reply from the next-step table starts the same way, naming only the work still to do ("This may take a while. I'll check it on a preview, then hand it to you to review and merge.").

## When the pick needs a connection

A connection is offered here and nowhere earlier, because now the person has asked for the thing it unlocks. Each is offered once. After a decline, never offer it again in this conversation, including in the next-step table.

**A pull-request option, and the session can't write to the store's repository** (no code host connected, a read-only connection, or a write that fails on sign-in partway through):

1. Say in one line what is missing and what connecting it does: with a code host that can write, the pull request is opened for them. Use ChatGPT's own connect or install suggestion for that host when the session offers one ([source access](../../../querying-noibu-data/references/source-access.md) has the rules). Never write re-authorization steps into the chat, never ask for a token, and never ask the person to type what the host can list.
2. The person says it's connected: check again from scratch, find the repository as source access describes, and carry on from the step that stopped. Code already written is reused, never rewritten.
3. They skip it, or no write is possible: carry on with [the patch hand-off](pull-request.md). Say in one clause that the pull request is prepared as a patch with its description ready to paste. In `full` this can't reach the merge gate: say so in the same clause, and stop at the hand-off.

**"Preview on a Shopify theme", and the Shopify app is off, read-only, or drops partway through:**

1. Say in one line that the preview theme is built through the Shopify app in ChatGPT, so connecting it to this store lets the build make an unpublished copy of the live theme. Use ChatGPT's own connect suggestion for it. When it is connected but can't write themes, say which permission is missing.
2. Connected: run [the Shopify app check](shopify-preview.md) again and carry on, reusing a preview theme this build already made after re-checking it.
3. Skipped, or still not able to write: say in one clause that the theme preview needs the Shopify app, and ask the question again without that option.

When either connection drops in another option, don't ask: carry on with the next way to see the change, or the next way to prove it is live, and say which in one clause.

## The next-step table

A shorter option ends with [the hand-off summary](handoff-and-start.md) and, as the last part of the same message, this table. It is chat text, never a card and never a question. The person answers by typing, and the reply resumes this build: the draft, the code, the pull request and the preview theme are reused, never made again.

```markdown
**What would you like to automate next?**

| Option | What it does |
|---|---|
| <Label> | <Description> |

Reply with the option you want, for example "<the first row's label, in lower case>".
```

Rows, in order, as written. The theme row only on a Shopify Online Store theme, and never an option the person declined a connection for.

| After | Label | Description |
| --- | --- | --- |
| `preview` | Launch an end-to-end test | Uses the draft and the code I already wrote: opens a pull request, checks a preview, and starts the test once it's merged and live. |
| `preview` | Prepare a pull request | Uses the code I already wrote: opens the pull request and stops. |
| `preview` | Preview on a Shopify theme | Builds an unpublished copy of your live theme with the change and checks it. Shoppers never see it. |
| `preview` | Stop here | Nothing else is created. You can pick this up later. |
| `pr` | QA it, then merge and start the test | Checks the change on a preview. Once you merge the pull request, confirms it's live and starts the test. |
| `pr` | Preview on a Shopify theme | Builds an unpublished copy of your live theme from the pull request's code and checks it. Shoppers never see it. |
| `pr` | Stop here | The pull request stays open for you to merge later. |
| `theme` | Prepare a pull request | Uses the code I already wrote: opens the pull request and stops. The preview theme is kept. |
| `theme` | Launch an end-to-end test | Opens a pull request from the code I already wrote. The checks are already done, so once you merge it, confirms it's live and starts the test. |
| `theme` | Stop here | Nothing else is created. The preview theme is kept. |

Nothing follows the line under the table. On "Stop here", reply with one line saying how to pick it up ("Say "continue the <title> test" and I'll carry on from the pull request."), and when a preview theme exists, ask whether to keep it ([shopify-preview.md](shopify-preview.md), "Deleting").

## Picking a build up later

"Continue the Quick add test", "continue PR #12": in the same conversation, read the build's `state.json` and carry on from the first step not yet done. In a new conversation there is no state: find the draft by title in `noibu_list_ab_tests`, find the branch or pull request by the test's flag key in the connected code host, confirm the flag key in the code matches the draft, and carry on (an open pull request goes to QA, a merged one to proof of live). Show the next-step table for where it stopped, not the summary.
