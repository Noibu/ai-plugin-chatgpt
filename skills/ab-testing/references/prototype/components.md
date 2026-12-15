# Components: how any test becomes a working prototype

**Every test gets a prototype.** Every ranked test, every draft, and any specific test the person describes can be previewed. Never answer "this one can't be prototyped". What changes from test to test is how the variation is drawn, and what the page under it is made from.

Pick the first design from this table, top to bottom. The first row that fits wins.

| The change | Component | Why this one |
|---|---|---|
| Keeps the page's own add-to-cart on screen (sticky add to cart) | `sticky-bar` | Mirrors the real button and its states, with validated props |
| Reorders whole sections | `move-block` | Moves the page's blocks as they are |
| Adds one short line, badge or banner of site copy next to a section | `insert-block` | Styled from the captured tokens |
| Changes a label | `replace-copy` | Patches the label in place |
| **Anything else** (a bar or drawer with other content, quick add on cards, a new section, a carousel, a filter or sort control, a redesigned block, a modal, a progress bar, a changed layout inside a block, a different gallery, several changes at once) | `custom` | Authored HTML, CSS and a small script, drawn on the page |

A variation can mix components (a `custom` bar plus a `move-block`). When a library component fits only part of the change, use it for that part and `custom` for the rest. [The design spec](spec-schema.md) lists every prop.

## What the page under the variation is made of

`capture.json` says how the live page was read (`level`) and, when the page is drawn rather than shown from screenshots, what it was drawn from (`composedFrom`). [Capture](capture.md) covers how each is produced. The builder puts one plain line on the page whenever it is not a measured capture at desktop size.

| `level` | `composedFrom` | The page is | Frame |
|---|---|---|---|
| `scripted` | absent | Screenshots cut into the page's measured blocks. Blocks can be drawn from code instead ([build from code](build-from-code.md)) | desktop |
| `snapshot` | absent | Screenshots stacked in order. Positions are approximate, and the page says so | desktop |
| any | `code` | Composed from the store's code, block by block (`built/<id>.html`). The page says it was not captured | desktop or mobile |
| any | `outline` | A simplified, labeled outline of the page. The page says it is not a capture | desktop or mobile |

The frame is the test's own target, `mobile` or `desktop`. It never comes from the size of the browser window. A browser screenshot is never shown in the phone frame, so **a mobile prototype is always composed**: from the code when a code source is connected, otherwise as an outline. A narrow browser window is not a phone. `build_prototype.py` and `validate_spec.py` both stop with a message when a mobile design meets a page shown from screenshots.

On a composed page the screenshots that were taken stay available as crop sources (see "Crops" below), so a phone-size page can still show the store's real product photo.

### A composed page

List the blocks in `capture.json` as `[{id, role?, text?, items?}]` and write `built/<id>.html` for each one the page shows. A listed block with no file is left out, and the builder says which. With no blocks listed, `built/mock.html` is the whole page.

- The add-to-cart button carries `data-role="atc"`, and its block lists the item: `"items": [{"id": "atc", "kind": "atc", "label": "Add to cart"}]`. The sticky bar and the simulated cart need it.
- An element whose label a `replace-copy` changes carries `data-nb-item="<itemId>"`.
- `text` on a block is what it shows. The copy rules check site copy against it.
- No scripts, frames, links to stylesheets, inline handlers or remote images. The builder refuses a file that would load or run something. Links and forms inside the page do nothing in the prototype.
- Shared styles go in `built/styles.css`. The builder scopes it to the composed blocks and removes anything it would fetch.

**An outline** (`composedFrom: "outline"`) is used when there is no code to read. It is the store's page with less detail, not a wireframe: the header, the blocks the data and the test name, and the tested area in detail.

- **Pictures are the store's own whenever a screenshot shows them.** A product photo, a hero or banner image and the logo are the same picture at any width, so each one is a crop of the desktop screenshots ("Crops" below), sized by the element around it. Crop each product photo on its own, a few pixels inside its edges so no neighbouring text or card comes with it. A grey box is only for a picture no screenshot shows, and its label says what goes there ("Product photo"). A page of grey boxes when screenshots exist is a failed build: `build_prototype.py` warns about it.
- **Text is what was read:** product names, prices, button labels and headings, in the page's order. Nothing invented.
- **Colours and type follow the store:** the button colour, backgrounds and heading weight the screenshots show, or `tokens` when a scripted capture read them.
- **No labels on the blocks.** Don't head a block with what it stands for ("Product carousel outline"). The page says once that it is a simplified page. A label is only for a part that was left out ("Reviews appear here").
- **Look at the built page** before delivering it when the session can show a local page, and fix a crop that cuts a picture or shows the wrong region. When the store couldn't be opened at all, say this in the first reply, as written: "I couldn't open your store, so this prototype uses a simplified outline of the page." When the store was opened but the test targets phones, say in one clause that the phone view is a simplified page and not a capture. The variation works on an outline like on any other page.

## `custom`

Write the variation as a small piece of HTML with its CSS and, when it needs behavior, a short script. The builder places it on the page, scopes its CSS to it, and runs the script with a sandboxed helper. Three placements:

- **`replace`** a block (`blockId`): the block is hidden in that version and the authored markup shows in its place. Use for anything that changes inside a block: quick add on product cards, a redesigned buy box, a new gallery, a different grid.
- **`insert`** before or after a block (`anchorId`, `position`): a new section or row.
- **`overlay`** on top of the page (`position`: `bottom`, `top`, `center`, `bottom-right`, `bottom-left`) with a `trigger` (`from-load`, `after-buybox`, `after-scroll-px`, `after-scroll-pct`, `cart-not-empty`): bars, drawers, modals, floating buttons, reminders. Bottom and top overlays push the page's padding like the sticky bar does, and the chat bubble moves above a bottom one.

**Make it look like the store, not like a mock-up.** Build the markup from the store's own parts: the fonts, colors, radius, letter spacing and button styles in `capture.json` `tokens` (and, with a code source, the theme's real class names and CSS), product titles, prices and labels read from the page (`copy`, block `text`, `siteCopy`), and images cropped from the screenshots. A replaced block should be indistinguishable from the original except for the change. Without `tokens` the builder uses neutral defaults (white, near-black, a system font).

### Crops

A crop shows part of a screenshot. Write it in `html`, or in a `built/*.html` file:

```
{crop:<shot>,x,y,w,h}
```

- `<shot>` is a screenshot listed in `capture.json`: the file name without its extension (`s0`, `header`, `borrowed-express`), or the `id` on its entry.
- `x,y,w,h` are whole numbers in that screenshot's own pixels, measured from its top-left corner. Read them off the screenshot itself. They are not CSS pixels of the page, which differ when the screenshot is scaled.
- It becomes a block-level element that fills the width of its container and keeps the region's proportions. Size it by sizing the element around it: `<div style="width:120px">{crop:s0,60,144,560,500}</div>`.
- It is not allowed in `css` or `js`.
- Each screenshot is embedded in the page once, however many crops and blocks use it. No image is cut or re-encoded.

`validate_spec.py` rejects a crop that names a screenshot not in `capture.json` or a region outside it. Run [`plan_slices.py`](../../scripts/prototype/plan_slices.py) again after adding a screenshot to `capture.json`, so its size is known.

`{img:<path>}` embeds a whole image file from the prototype folder. Each use adds the file to the page again, so prefer a crop for anything that comes from a screenshot.

### Real elements, never drawings

Anything branded or provided by a third party (express checkout and wallet buttons such as Shop Pay, Apple Pay, Google Pay and PayPal, card logos, buy-now-pay-later messages, review stars and widgets, trust badges, chat launchers) is never drawn, retyped or imitated in HTML. Find where the store already shows it ([capture](capture.md)): the cart page, the cart drawer, another product, the first checkout step. Save that screenshot as `shots/borrowed-<name>.jpg`, list it under `borrowed` in `capture.json` as `{name, page, file, note}`, and show it with a crop: `{crop:borrowed-<name>,x,y,w,h}`.

If the store shows it nowhere, or no screenshot could be taken, say so and ask before going on. A clearly labeled neutral placeholder ("Express checkout buttons appear here") is the only fallback, never a fake logo. `validate_spec.py` rejects payment brand names written as copy and drawn brand marks.

### Placeholders the builder fills

| Placeholder | Becomes |
|---|---|
| `{crop:<shot>,x,y,w,h}` | part of a screenshot (above) |
| `{img:<path>}` | an image file in the prototype folder, embedded |
| `{cartCount}` | the simulated cart's count, live |
| `{productTitle}`, `{price}`, `{atcLabel}` | the values in `capture.json` `copy` |

### Behavior

Behavior goes in `js`, run once as `function (root, NB) { … }` where `root` is the component's element. The helper `NB`:

| Call | Does |
|---|---|
| `NB.add()` | adds to the simulated cart through the page's own add-to-cart |
| `NB.cart()` | the simulated cart count |
| `NB.toast(text)` | shows a short message on the page, for actions the prototype doesn't model ("Opens checkout (prototype, not the real store)") |
| `NB.on(fn)` | `fn('render')` after every redraw, `fn('scroll')` on scroll |
| `NB.version()` | the version on screen (`A`, `B`, …) |
| `NB.scrollTo(blockId)` | scrolls the page to a block |

Scripts never make requests, store anything, read cookies, open windows or navigate (`validate_spec.py` rejects `fetch`, storage, `location`, `window.open`, external URLs, `eval`). HTML and CSS have no scripts, frames, forms, inline handlers or external URLs. The finished page makes no network request when it opens.

### Copy in `custom`

Every piece of visible text in the HTML must be on the captured page, or declared in `copy[]` with its source: `site-copy` (on the page), `user` (the person typed it; claims follow the copy rules in [the edit engine](edit-engine.md)), or `skill` (a short neutral label you wrote: at most four words, no numbers, no claims, such as "Check out", "View cart", "Add to cart"). Numbers that change (the cart count) use placeholders, not literals.

### `render: "shot"`

Draws the variation as a still instead of markup: `img` names a listed screenshot, whole (`"<shot>"`) or a region of it (`"<shot>,x,y,w,h"`). Use it only when a screenshot of the change exists, for example the same element as it already appears on another page of the store, listed under `borrowed`. Never change the live page to get one unless the session has an approved way to do that and [capture](capture.md) covers it. Add a second `custom` overlay when a tap should do something.

### `describe`

One plain sentence of what the shopper sees. It becomes the version's description, the line under the page's title and part of the notes for developers, so write it for a merchant.

## Fast path and `custom`

The four library components are faster to edit (a few validated props) and carry the strongest guarantees. `custom` costs more per edit, because the markup is rewritten, but has no limits. An edit that outgrows a library component ("make the sticky bar show the last viewed products too") converts it to `custom` in one set of ops: `remove` the old component, `add` the custom one that reproduces it plus the change.

## Seed defaults

| Test says | Seed |
|---|---|
| Sticky add to cart, bar after scrolling past the button | `sticky-bar`, `trigger.mode: after-buybox`, `position: bottom`, `show: {title: true, price: true}`, `cta.label: inherit`, `cta.style: inherit`, `style: {background: inherit, border: top, shadow: true}`, `avoid: ["chat"]` |
| Move X above / below Y | `move-block` |
| Add the shipping / returns line by the button | `insert-block`, `kind: text`, the exact line from `siteCopy` or the policy read, `source: site-copy` |
| Change the button text to … | `replace-copy`, `source: user` |
| Check out reminder once the cart has something | `custom` overlay `bottom`, `trigger: cart-not-empty`, `{cartCount}` and a Check out button that toasts. Spec `scenarios` is not needed: the builder adds "Put an item in the cart" |
| Quick add on collection cards | `custom` `replace` of the grid block, cards rebuilt from crops of the grid's screenshot and its text, each button calling `NB.add()` |
| Anything else | `custom` with the placement that matches where the shopper sees it |

Every seed sets `viewport` to the size the test targets. A sticky bar needs an add-to-cart button on the page: a captured item of kind `atc` on a scripted capture, an `atc` region marked on its screenshot on a snapshot page, or the `data-role="atc"` button on a composed page.

A dormant native component found by the capture or in the code (`dormantNative`, a `native-component` entry in `codeRefs`) sets `implementation: "native"` and its real props where they map.

## Scenarios

`spec.scenarios` adds buttons to the "Try it" panel for states the person needs to reach: `{label, action}` with `add-to-cart`, `reset-cart`, `top` or `scroll:<blockId>`. Add one whenever the variation only shows in a state the page doesn't start in (a full cart, a scrolled position, a section far down).
