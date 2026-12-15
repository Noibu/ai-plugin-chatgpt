# The interactive prototype ("Preview test")

Read this when a Preview test request arrives, when "Create a specific A/B test" has its test, and on every turn while a prototype is open (`state.json` says `editing` or `confirmed`).

The prototype is the deep view of one test: a single page with a copy of the store's real page and the variation working on it (scroll, tap, switch between Original and Variation), plus the test's summary: what changes, why, how it is set up, and notes for a developer. One line at the top says it is a prototype and nothing on it is live. The person changes the design by typing in the chat. The page only shows.

**The prototype never creates, pushes or starts anything.** It never calls `noibu_create_ab_test`, never writes to the store, a theme or a repository, and never opens a branch. It is not variation code. Creating the test stays a separate request ([draft creation](../create-drafts.md)).

Attended only. A scheduled or unattended run never builds a prototype. Its board still shows the button for whoever opens the conversation later.

## Files to read

| File | Read when |
| --- | --- |
| [connections.md](connections.md) | Preparation step 2: what the page can be built from, and the one offer to connect more |
| [capture.md](capture.md) | Preparation step 3: screenshots and the page read, at the level the session allows |
| [build-from-code.md](build-from-code.md) | Step 2 chose the store's repository or live theme |
| [components.md](components.md) | Step 5: choosing the first design for any test |
| [spec-schema.md](spec-schema.md) | Writing the seed or any edit |
| [edit-engine.md](edit-engine.md) | Every typed message while `editing` |
| [deliver.md](deliver.md) | Giving the person the file, the first time and after every version; "share it with my team", "send me the file" |

Scripts, all run as `python3 -B scripts/prototype/<name>` on the prototype's folder: `plan_slices.py`, `validate_spec.py`, `build_prototype.py`, `prune_css.py`. Never hand-write or edit `index.html`, `prototype-spec.json` or anything under `spec-history/`. A script that stops prints why and writes nothing: fix its input and run it again. Never edit or patch a script.

## How a prototype starts

| Where | The test comes from |
| --- | --- |
| **Preview test** on the board, or the same thing typed ("preview test 2", "show me a prototype", "can I see it working first") | `page.json` `tests[rank-1]` |
| A typed request naming a draft ("preview draft 891"): one in `drafts`, or a ranked test since created | That entry of `drafts`, or the test with that `draftId` |
| "Create a specific A/B test", once the narrow pass has written its test | `page.json` `tests[0]`, `origin: "user"` |

For a board action, load this conversation's `candidates.json` and match the action's report id, rank, title and hash, as a Create request does. If they don't match, say the board is out of date and offer a fresh run. A hash that differs only because this test's design was confirmed since the board was shown is expected: reopen its prototype. A test from another conversation is never previewed: offer a fresh run.

A request for a test whose prototype already exists in this conversation reopens it: give its latest file again with the first reply's line, and build nothing.

## The folder and its state

Everything lives in `prototype/<key>/` beside `page.json`, in the task's output folder. `<key>` is the test's rank (`1`, `2`) or `draft-<id>` for an entry of `drafts`.

| File | Written by | Holds |
| --- | --- | --- |
| `test.json` | you | The test's `page.json` entry, including `prototypeViewport`. For a draft with no matching test: `title`, `what`, `why`, `setup` built from the draft's fields, `createInput` as the draft has it |
| `context.json` | you | `domain`, `goal`, `dataLine`, `origin` (`finder`, `user` or `draft`), `draftId`, `requestedBy` (the person's first name when known, else "the merchant"), `captureLine`, `builtFrom`, `caveats`, `designAnswers`, `codeRefs`, `dormantNative` |
| `state.json` | you, then the scripts | `key`, `rank`, `source` (`finder`, `draft` or `requested`), `title`, `draftId`, `connections`, `createdAt`. The scripts add `state`, `version`, `builtFrom`, `viewport`, `captureLevel` |
| `capture.json`, `shots/` | you, then `plan_slices.py` | The page ([capture](capture.md)) |
| `built/` | you, `prune_css.py` | Code-built or composed blocks |
| `seed.json`, `ops-<n>.json` | you | The first design, and each edit |
| `prototype-spec.json`, `spec-history/`, `spec-final.json`, `page-update.json` | `validate_spec.py` | The design, its versions, and what a confirm changes in `page.json` |
| `index.html` | `build_prototype.py` | The page. Each version is copied to the output location as its own file ([deliver](deliver.md)) |

`origin` is set when the folder is made and never inferred later. A draft that matched a ranked test is `finder` and keeps that test's `why`.

The `connections` block in `state.json`, written by the connection check before anything is built:

```json
"connections": {"checkedAt": "2026-12-10T15:00:00Z", "platform": "shopify",
                "codebase": {"host": "github", "repo": "owner/name", "branch": "main"},
                "liveTheme": {"name": "Dawn", "id": 123, "via": "noibu"},
                "asked": true, "declined": [],
                "tier": "tier1-codebase"}
```

`codebase` and `liveTheme` are `null` when not found. `tier` is `tier1-codebase`, `tier2-live-theme` or `tier3-screenshots`. A later prototype in the same conversation copies the block.

States: no folder, then `editing` (a working copy exists), then `confirmed` (the person said they are done). A design edit after a confirm returns it to `editing`. Read `state.json` at the start of every turn while a prototype exists: the design and its history are on disk, never only in the conversation.

## Preparation

The first message of the preparation starts with this line, as written, and says nothing else. A requested test has already had its own opening line from the narrow pass, so it gets none here.

> This may take a while. I'll build a working copy of your page with the variation on it, then give it to you to try.

Then, in as few messages as the steps allow:

1. **Set up the folder:** `test.json`, `context.json`, and `state.json` with its identity fields.
2. **Check what the page can be built from** ([connections](connections.md)). It decides the source, may ask one question, and writes `connections`.
3. **Capture the page** ([capture](capture.md)), then run `plan_slices.py`. With the repository or the live theme as the source, build blocks from code as [build from code](build-from-code.md) describes.
4. **Ask the design questions**, only when the test leaves a choice that neither the data nor the capture settles: where the change goes, which devices, which version of the idea, what it says when no site copy fits, which real element to reuse. At most three, in one go, as pick-one questions with the option the data supports first. Start the question with what the run found, in one short clause ("Your cart shows Shop Pay, PayPal and Google Pay today."), and say plainly what a test can't choose ([platform restrictions](../platform-restrictions.md)). Skip them when the test already names the placement. Answers go into `context.json` `designAnswers` and into the seed.
5. **Seed the design.** Pick the component from [components](components.md) that fits the test's `what` and `devNotes` (the test's `prototypeComponent` is a hint), write `seed.json` ([the design spec](spec-schema.md), "Seed"), and run:

   ```shell
   python3 -B scripts/prototype/validate_spec.py init prototype/<key> prototype/<key>/seed.json --summary "Initial design from the recommendation."
   ```

   Use "…from your request." for a requested test and "…from the draft." for a draft. When the capture or the code found a dormant native component with the same purpose, seed from its settings. When no library component fits, the design is a `custom` component: every test gets a working prototype.
6. **Build and deliver.**

   ```shell
   python3 -B scripts/prototype/build_prototype.py prototype/<key>
   ```

   It writes `index.html` and prints its size, or `not built:` and the reason. Deliver it as [deliver](deliver.md) describes: a file, linked as "Open the HTML prototype". Never publish it as a Site. Don't show the board again.
7. **The first reply**, as written, then the file's link on its own line ([deliver](deliver.md)):

   > The prototype is ready. Open it below, then tell me what to change, for example "make the bar black" or "show it from the first screen". When you're happy with it, say "I'm happy with this design".
   >
   > Open the HTML prototype

   Before the line, add one sentence only when it applies: the page was built from screenshots, composed from code without a capture, or is a simplified page. Nothing else: no design summary, no board. If something failed, one line saying what failed instead.

## The loop

While `state` is `editing`, read each typed message in this order:

1. A confirmation, a share, a file request or a create request ("Leaving the loop" below).
2. A design edit (look, position, trigger, which details show, the tested element's copy, block order, an added row): [the edit engine](edit-engine.md).
3. A change to the test itself (metric, targeting, title, hypothesis): change `setup` and `createInput` together in `page.json` ([draft creation](../create-drafts.md) has the mapping), run `build_page.py`, copy the entry into `test.json`, then rebuild the prototype and deliver the new file so its summary matches. If the test is already a draft in Noibu, the draft is not edited: say so in one line.
4. A question ("does it cover the chat?", "what happens on desktop?"): one or two sentences from the design and the capture. No rebuild.
5. A different test ("actually test the cart page", "show me test 3"): leave this prototype as it is, so it can be reopened, and handle the request from the skill's start.

One message is one version. After each version: build, deliver the new file, and reply with what changed in plain words (one or two short lines, any assumption in parentheses), the link "Open the HTML prototype" on its own line, then exactly "Anything else to change?". No board.

## Leaving the loop

Nothing on the page is a button. The person types.

| Typed | Does |
| --- | --- |
| "I'm happy with this design", "looks good", "that's the one", "I'm done" | Confirm (below), then the test's summary and the question of what to automate |
| "share it with my team", "send it to my team" | [Deliver](deliver.md), "Share it with my team" |
| "send me the file" | [Deliver](deliver.md), "Send me the file" |
| "create the test in Noibu", "make it a draft" (only without a draft) | [Draft creation](../create-drafts.md) for this test. It ends on the test's summary and the question of what to automate. The prototype stays open |
| "build it", "implement it", "write the code", or a click on **Automate the implementation** for this test | Confirm the design as it stands (below), then [the build](../build/README.md). Its question reads "Design confirmed. What would you like to automate?" |
| After a confirm: "keep editing", or a design edit | `state` back to `editing`. For "keep editing" reply exactly "Tell me what to change."; an edit goes straight to the edit engine |

### Confirm

```shell
python3 -B scripts/prototype/validate_spec.py confirm prototype/<key>
```

It writes `spec-final.json`, sets `state` to `confirmed`, and writes `page-update.json`: what the confirmed design changes in the test's entry. Copy it into `page.json`, on that test or draft entry, without retyping:

- `design`, `prototypeComponent`, `prototypeViewport`, `what`, `devNotes` and `variationName`: as the file has them.
- `setup.variations`: the file's `setupVariations`.
- `createInput.variations`: rename the variation to match `variationNames` when an edit changed its name. A design with a second variation adds it there too, with the traffic split equally ([draft creation](../create-drafts.md) has the mapping). The control never changes.
- Title, hypothesis, success metric and targeting change only when an edit changed how the test works. If one did, say so in one line and show the new hypothesis once.

Run `build_page.py page.json` so `candidates.json` carries the design. Don't rebuild the prototype or send a new file: confirming changes nothing the page shows. The one exception is a confirm that changed the title, hypothesis, metric or targeting, which gets one rebuild and a new file so the page's setup matches.

**Then the summary and the question.** Go into [the build](../build/README.md) with this test, and its draft when one exists, as the pick, as an **Automate the implementation** click does. Its environment check runs silently, then [run modes](../build/run-modes.md) gives the test's summary table, with its Design row, and the question, worded "Design confirmed. What would you like to automate?". Write nothing of your own before the summary: no sentence saying the design is confirmed, no version, no link. Never show the board, here or after any other step of a prototype. Sharing, creating the draft alone and more editing are never options of that question; the person types them. Nothing is created or written until the question is answered.

## Coming back to it

A prototype in `editing` or `confirmed` is work in progress. When the conversation continues after a break or a summary, read `state.json`, `prototype-spec.json` and this file before answering, name it as "the prototype of <title>", and carry on: the first reply's line again for `editing`, the summary and the question again for `confirmed`. "Start over" keeps the prototype's files but begins the skill from its first question.
