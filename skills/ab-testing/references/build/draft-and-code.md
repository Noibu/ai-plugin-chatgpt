# The Noibu draft and the variation code

Read this once the option is known. It runs in every option.

## 1. The Noibu draft

- **A draft already exists** (a Create click, a draft from the table, or the roster check found one): adopt it. Read its id, key and variation names from `noibu_list_ab_tests` and compare its setup with the test's `createInput`. If they differ, show the differences in one short list and ask whether to keep the draft as it is or update it to match. Update it (`noibu_update_ab_test`, drafts only) only on that yes.
- **No draft yet:** create it as [draft creation](../create-drafts.md) describes, steps 2 to 6: `createInput` exactly as the file has it, one draft, the roster read again after a timeout. Picking an option is the request to create it. If the person asked for changes first, apply only those to `page.json`, rebuild, and say which fields changed.
- **A draft with no hand-off entry** (named by id, never seen in this conversation): use the draft as Noibu has it. Create nothing.
- Record `draftId`, `flagKey` and `variationKeys` in the build's `state.json`, and treat them as [the SDK reference](../shared/noibu-feature-flag-sdk.md) says: read back from Noibu, never typed from memory. Keep the test's `consoleFollowUps` (for example a country condition the create tool can't set) for the hand-off.

## 2. Noibu's own implementation code

The test's page in the Noibu console has an Implementation panel with the snippet Noibu generates for that flag. This session usually can't open the console: the browser here isn't signed in to Noibu, and signing in for the person is never done.

- Write the flag read from [the SDK reference](../shared/noibu-feature-flag-sdk.md), "Reading the assignment" and "The gating helper", including its defensive read of the assignment.
- If the person pastes the Implementation panel's code, compare its read of the assignment with that section and follow the section's instruction when they differ.
- Don't ask for the snippet before writing. Say in the hand-off that the code follows the SDK reference and was not compared with the console's snippet, and give the draft's link so a developer can compare.

## 3. The variation code

Read [platforms](../shared/platforms.md) and [platform restrictions](../platform-restrictions.md) first. Write every line under the blast-radius rules.

1. **Find where the change goes.** Start from the test's hand-off fields: `surface` and `surfaceTemplate` (which page type), each variation's `devNotes` (what changes) and `selectors` (recorded only after a scripted read), `siteFacts` (what is already on the page), and `design.codeRefs` when a prototype was built from code. Search the source for those selectors, for the copy on the element, or for the template that renders that page type. When the source disagrees with what the site read recorded, the source wins: the read saw the rendered page, the source is what ships. Say so in the hand-off when it happens.
2. **Save each file you will touch, untouched,** under `build/<key>/original/<path>`, exactly as the source has it.
3. **Write the changed files** under `build/<key>/changed/<path>`, with any new file:
   - The gate follows the SDK reference's "The gating helper": reuse the codebase's own Noibu helper and conventions when it has them, otherwise add the documented helper once. Don't introduce conventions the codebase doesn't have.
   - Place it as platforms says (where the surface lives, and where the helper loads for a change above the fold), deferring to what the codebase already does.
   - Don't gate the variation by screen width when targeting is set in Noibu ("mobile" includes tablets). The flag decides.
   - Use the store's own components and design tokens, so B looks native.
   - Prefer new files included behind the gate over edits to shared ones.
4. **A confirmed prototype design** (`design.confirmed` on the variation) is what the code implements: "From a confirmed design" below. Every difference between the code and the design is kept for the hand-off.
5. **Review the change file by file** before going on. For each changed file, say which templates and pages render it, and confirm every visible change is inside the gate. Search the change for anything that only makes sense for one product or page in a shared file (a handle, an id, a SKU, an image path, a price, one product's title) and move it into data or an explicit scoped condition. If it can't be made safe, stop before anything is pushed and handle it as the environment check handles a test that can't ship.
6. **Build the patch:**

   ```shell
   python3 -B scripts/build/make_patch.py build/<key> --flag-key <flag key>
   ```

   It writes `ab-<slug>.patch` and `files.md`, or prints what is wrong and writes nothing: a changed file that is identical to its original, a JSON file that no longer parses, a script with unbalanced brackets, or no changed file that mentions the flag key. Fix the files and run it again. Never hand-write the patch. When the session can run the codebase's own checks (a linter, a script syntax check) cheaply, run them too and say which ran.

Nothing is pushed, uploaded or published in this step.

## 4. Showing the code ("Just show me the code")

The point of this option is that the person reads the code before anything leaves the chat.

- Deliver `ab-<slug>.patch` as a file.
- In the chat: the table from `files.md` (each file and why it changes); the change itself in a code block when it is under about 150 lines, otherwise the part that renders variation B and a pointer to the patch; a "Blast radius" line (where each file renders, and that visitors in the original see no change); how to see each version ([QA](qa.md), "Seeing variation B"); the draft's link with its flag key and variation names; the console follow-ups; and one line saying nothing was pushed or published.
- Then [the hand-off](handoff-and-start.md).

## From a confirmed design

The code implements the confirmed design's settings (`design.spec`) and differs only where the blast-radius rules or the platform require. The prototype's own markup and script show the behavior and the look the merchant confirmed. They are a reference, never code to paste.

**`sticky-bar` on Shopify**

1. Check for a native component first. When the capture or the code found a dormant sticky add-to-cart, turn that component on or restyle it under the flag, and change its trigger through its existing state attribute, not new script.
2. Otherwise add a snippet rendered only in the flag branch, with scoped CSS, `position: fixed`, `inert` and `visibility: hidden` while hidden, and bottom padding on the content equal to the bar's height while it shows.
3. The bar's button clicks the existing add-to-cart control inside the product form. Never the cart API. Its label mirrors that control's, including "Added" and disabled states, unless the design's `cta.label` holds the merchant's own copy.
4. Triggers: `after-buybox` with an IntersectionObserver on the page's button (top margin equal to the sticky header's height); `from-load` always; scroll triggers on a passive scroll listener.
5. Move a chat widget above the bar while it shows by offsetting its container, never by editing the vendor's script.
6. Colors: `inherit` uses the theme's own button and background settings; explicit colors from the design go into the snippet's scoped CSS as written.

**Express checkout buttons on Shopify.** Render the theme's own dynamic checkout buttons (`{{ form | payment_button }}` in the product form, `{{ content_for_additional_checkout_buttons }}` on the cart) and gate their visibility: hidden for the original from first paint, shown when the assignment is B. Never build wallet buttons by hand, and never pick or reorder wallets: Shopify chooses them per shopper. Say in the pull request that Shopify's accelerated checkout script loads for every visitor, a small page-speed cost to watch.

**`move-block`, `insert-block`, `replace-copy`.** Move the block-level section, not an element inside it, behind the gate, and check that the moved or inserted block does not push the tested element out of view on load. `insert-block` copy is exactly the design's text, never rewritten. `replace-copy` changes only the label and keeps the element, its handlers and its analytics.

**`custom`.** Rebuild the same experience in the store's own stack: its section, snippet or component conventions, its tokens, its event handling. What the prototype only simulated becomes real where it belongs: a checkout button links to the real checkout, quick add uses the theme's existing product form, a cart count reads the platform's cart. Everything stays behind the flag.

**What the hand-off and the pull request say about the design:** a "Design" section with the confirmed version, the merchant's edits as they said them (`design.editLog`), copy the merchant supplied marked as theirs, and each difference from the design with its reason.
