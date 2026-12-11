# QA on the preview

Read this when the option includes QA (the end-to-end run, "Preview on a Shopify theme", or "QA it, then merge and start the test"), and again when QA was put off until the code is live.

QA answers two questions: does the original still work exactly as today, and does variation B do what the test says. It is honest about what it could not check. **A check that was not run is "Not checked", never a pass.**

## Where QA runs

Use the way to see the change that the environment check recorded: the unpublished preview theme ([shopify-preview.md](shopify-preview.md)), the pull request's own preview deployment, or a staging address. With none, QA runs on the live store after the merge and before the start. Say that at the merge gate.

Before testing, confirm the preview serves this change: the flag key is in the page's source or in the file the preview serves.

## What the session can do

Check for script access before starting, and ask once if this conversation has not already ([script access](../script-access.md)). Then use the highest level that works, and record it in `state.json`.

| Level | What QA covers |
| --- | --- |
| Scripts allowed | The original and variation B, with B shown by script ("Seeing variation B") |
| A browser without scripts | The original on the preview: that the change broke nothing for visitors who are not in B. Variation B is not shown. Say so in the verdict, and give the person the line to paste |
| No browser | Nothing is checked. The hand-off gives the checklist below for the person to run, the verdict is "Not checked", and it carries the desktop-app line from [script access](../script-access.md) |

**Phone size.** ChatGPT's browser may not be able to show a page at phone width. Check a test that targets mobile at phone width only when the session's browser documents a way to do it. Otherwise run the checks at the width the browser has, say plainly that phone size was not checked, and, when the Shopify app can take a phone-width screenshot of the preview theme, use that to show the original's layout at phone width. That screenshot can't show variation B.

## Seeing variation B

A draft test gives every visitor the original, and Noibu has no tool to force a variation ([the SDK reference](../shared/noibu-feature-flag-sdk.md)). So before the test starts, B is seen by switching it on in one browser:

- **When the codebase has its own QA override** (the SDK reference lists the one convention seen so far), use it, and give the person that link.
- **With script access:** on the preview page, add the gating helper's class for variation B to the page's root element through the approved way to run a script, then check that B's markup rendered. This changes only this browser's copy of the page.
- **Without it:** B is not shown in this session. Give the person this, with the real class filled in, in the hand-off: open the preview link, open the browser's developer console, paste `document.documentElement.classList.add("nb-test-<variation name>")`, and press Enter. Reloading the page brings the original back.

When part of B's behavior does not follow from the class alone (code that runs only on a real assignment), say which part was not shown. Never add a forcing parameter to the variation code unless the person asks for one.

## The checks

Run them on the pages the test names first (its `surface` pages), using one ordinary product and, when the store has one, one product with options. Use only real controls: the store's own buttons and inputs. Compare with the live store where a difference would matter.

1. **Add to cart** through the real button, then the cart count and the cart.
2. **Product options** through the real inputs: the price and the picture follow the option chosen.
3. **Page loads:** the pages render, with no broken pictures, no sideways scrolling and, with script access, no new script errors or failed requests.
4. **Error messages on screen:** read the visible text of each page, and again after add to cart and after an option change, for the store platform's error text ("Liquid error", "translation missing", "something went wrong", "page not found", a bare "undefined" or "NaN"). A message on the preview that the live store does not show is a failure. One on both is there already: list it as a warning.
5. **The change itself, for the original:** the tested element looks and works as on the live store. Nothing of B is visible.
6. **The change itself, for variation B** (only when B can be shown): B renders where the test says; its main interaction works end to end; the original's elements B replaces are gone or unchanged as designed; nothing else on the page moved.
7. **Parity with a confirmed prototype** (only when a design was confirmed and B can be shown): compare the built variation with the prototype file at the same scroll positions (top, middle, end): where the component shows, its copy, its colors, when it appears. A missing component or a wrong trigger fails. Anything else is a note for the hand-off.

**The cart.** These checks add to the cart in the person's own browser session. Before the first add, note each cart line and its quantity. Afterwards set each line back with the cart's own controls: remove only what QA added, and return a changed quantity to what it was. Never clear the cart. Never type into a payment field, never place an order, and stop at the first checkout step that asks for personal details.

**The preview theme stays in the browser.** Shopify remembers a preview theme per browser, so after QA on one, open `https://<domain>/?preview_theme_id=` (with nothing after the equals sign) to put this browser back on the live theme, and confirm the preview bar is gone. Otherwise the person, and any later site read, keeps seeing the preview.

Say in one short message what the person is about to see before driving the browser on a page ("I'll open the product page on the preview, add one item to the cart, then take it out again").

## When something fails

Fix a defect that the change caused: correct the files in `changed/`, run `make_patch.py` again, commit to the same branch (when a pull request is part of the option) and write the files to the same preview theme again, then run the affected checks again. Up to three rounds. A failure that remains, or one whose fix is not clear, stays a failure in the verdict: the build never weakens a check to pass it.

A defect that is also on the live store is not this change's: list it as a warning.

## The verdict

One of, as written:

- **PASS**: every check ran and passed, for the original and for variation B.
- **PASS WITH WARNINGS**: nothing blocks. List each warning.
- **FAIL**: for each failure, the page, the steps, what was seen, and the likely cause in the change.
- **NOT FULLY CHECKED**: nothing failed, but something was not checked (variation B, phone size, a page that would not load). Name each.

Then the table, one line of evidence per row, with "Not checked" and the reason where it applies:

```markdown
| Check | Original | Variation B | Evidence |
|---|---|---|---|
| Add to cart | Pass | Not checked: script access is off | <one line> |
| Product options | | | |
| Page loads | | | |
| Error messages on screen | | | |
| The change itself | | | |
| Matches the confirmed design | n/a | | |
```

Under it: where QA ran (the preview's link, and the theme's name when there is one), the width it ran at, the pages and products used, how B was shown, and that the cart was put back as it was.

Keep the verdict for [the hand-off](handoff-and-start.md). When this build opened a pull request and the connection can comment, add the verdict and the table to it as a comment. No screenshot that shows a person's details goes into a pull request.
