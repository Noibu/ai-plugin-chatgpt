# Hand-off, the merge gate, and starting the test

Read this when the work the chosen option promised is done.

## The hand-off summary

One short message of plain text, with only the lines that apply:

- The A/B test in Noibu, linked ([console links](../../../querying-noibu-data/references/console-urls.md)), with its flag key and variation names, and that it is a draft.
- The pull request, linked, and any older one to close. Or the patch file, and that nothing was pushed.
- The preview: its link, the theme's name when there is one, and how to see variation B ([QA](qa.md), "Seeing variation B").
- The QA verdict, its table, and every warning. Or that QA will run on the live store after the merge and before the start.
- The design, when a prototype was confirmed: the version, the merchant's own copy, and each difference between the code and the design with its reason.
- That the flag read follows the SDK reference and was not compared with the Implementation panel in the Noibu console, unless it was.
- The test's `consoleFollowUps`, as steps to do in the Noibu console before the start.
- Overlap with running tests, and anything else that is the person's call.

Then the gate for the option:

- **Launch an end-to-end test:** the merge gate below.
- **Any other option:** the next-step table from [run-modes.md](run-modes.md), as the last part of the same message. Nothing after it. Wait.

## The merge gate

Ask one question: "Have you merged the pull request?" Options, as written:

- "I've merged it": "I'll confirm the code is live, then ask before starting the test."
- "Hold, I want changes": "Tell me what to change and I'll update the pull request."

The person merges. Never merge, approve or enable auto-merge yourself, even when the connection could. "Hold, I want changes": make the change in `changed/`, run `make_patch.py` again, commit to the same branch, refresh the preview, run the affected QA checks again, and return to this gate.

When the change was handed over as a patch, there is no gate to wait at: say that the build picks up from here when they tell you the change is live.

## Proving the code is live

After "I've merged it", or a later "it's live":

1. **Confirm the merge** by reading the pull request's state ([pull-request.md](pull-request.md), "Is it merged?"). Not merged: say so and go back to the gate.
2. **Prove the code is live** with the method the environment check recorded: the live theme's file read through the Shopify app or through Noibu and found to contain the flag key; or the served page or file opened in the browser and found to contain it. A deploy takes time: check again a few times over about ten minutes, and say what is still pending. If it never shows up, stop and say so.
3. **The person's word** is the last resort, only when nothing above can be read. Ask them to confirm the deploy finished, and record that the proof was their confirmation.
4. **QA that was put off** runs now on the live store ([QA](qa.md)). A draft test still shows everyone the original, so this is safe. Any failure: stop, and don't offer the start.

**Never start a test whose code is not live.** Visitors assigned to a variation that isn't there see the original while being counted in the variation, and that data can't be repaired.

## Starting the test

Starting changes what shoppers see, so it is confirmed at this moment, whichever option led here.

1. Say in one or two lines what was proven (merged, live, and how it was proven) and what starting does: Noibu begins assigning visitors, and the variation shows to its share of them.
2. Ask: "Start “<title>” now?" Options, as written:
   - "Start the test": "Noibu starts assigning visitors now."
   - "Not yet": "The test stays a draft. Say "start the <title> test" when you're ready."
3. On "Start the test": read the roster again and confirm the test is still a draft with the same variations, then call `noibu_advance_ab_test` with status `RUNNING` and the call metadata (`skillStep: "start-test"`). After a timeout, read the roster before trying again.
4. Confirm from the roster that the status reads Running, and give the test's link.
5. **Check an assignment** when script access is on: on the live page, read the assignment as [the SDK reference](../shared/noibu-feature-flag-sdk.md) says, and confirm it returns a live reason with no error and that the page shows that version. Say which version this one visit landed in, and that one visit doesn't prove the other version is reachable. Without script access, say this was not checked.
6. **What happens next,** in a few lines: how long to let it run before reading anything into it, the lifecycle limits from the SDK reference (a stopped test can't be resumed), and that results are a question to ask here later.
7. **A preview theme** this build made: ask whether to keep it ([shopify-preview.md](shopify-preview.md), "Deleting"). A pipeline's own preview usually expires by itself; say so.

**A start asked for in words** ("start the quick add test"), outside an end-to-end run: find the draft in the roster, prove its code is live as above (the flag key in the live theme's file or in what the store serves), run any QA that was put off, then ask the same start question. When the code can't be found live, say so and don't start.

Pausing or stopping a test is never part of a build. Each is its own request, confirmed when asked, and stopping is permanent.
