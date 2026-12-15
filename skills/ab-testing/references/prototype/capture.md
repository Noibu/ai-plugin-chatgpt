# The reference capture

Read this at the capture step of a prototype's preparation. The capture is the prototype's picture of the live page: screenshots, plus the facts needed to make its parts work. It runs whatever the page is built from. A code-built page is checked against it, and any block that can't be built falls back to it.

It writes `prototype/<key>/capture.json` and the screenshots in `prototype/<key>/shots/`. Then `plan_slices.py` works out which rows of which screenshot show each part of the page.

Rules that hold at every level:

- **Storefront pages only.** A capture never touches the cart, never fills a field and never goes past the first checkout step.
- **The surface is the test's page:** its `surface`, the product page the finder read for a product test, and the top market's prefix on a multi-market store. Reuse the tab the finder used when it is still open.
- **The browser is at desktop size.** It can't be set to phone width, and a narrow window is not a phone. Never describe a capture as the mobile page. A mobile prototype is composed instead (below).
- **Look at every screenshot before it goes on the page.** The prototype can be shared. A screenshot that shows a person's name, email, address, order or saved payment detail is trimmed or left out, even when that costs a block. The capture scripts blank account areas and typed text, but they work by pattern and can miss a name in ordinary page text.
- **Screenshots are saved as files** in `shots/`, JPEG or PNG, at the size the browser gives. Don't resize, convert or edit them. If the session can't save a screenshot as a file a script can read, the level is `none`.

## Pick the level

Use the level the finder's [site read](../finder/site-read.md) reached in this conversation, and check again only if something changed. If this conversation has not yet checked for script access, [check and ask once](../script-access.md) before the capture.

| Level | When | What it gives |
| --- | --- | --- |
| `scripted` | The session has an approved way to run a script in the store's pages that may click | Measured blocks, the store's colours and fonts, copy as written, and which hidden components exist |
| `snapshot` | The session can open the page and save screenshots, but can't run a script | Screenshots stacked in order. Positions are approximate and the page says so |
| `none` | No browser, or screenshots can't be saved as files | Nothing from the live page. The prototype is composed from code or drawn as an outline. With no browser, the first reply carries the desktop-app line from [script access](../script-access.md) |

Script access is asked for once per conversation, never twice. A person who declined it for the find run is not asked again here.

## Scripted

The rules for running a script in a page are the site read's: pass a script file's text unchanged, wait for its promise, take the one value it returns, and never retype or edit a script. All of these scripts change the page for a moment, so none may run in a read-only evaluator. They are in `scripts/walkthrough/`.

1. **Open the surface** and wait for it to load.
2. **Run `capture.js`.** It dismisses consent banners (decline or close, never accept), stops animations and carousels, reads the page, then hides floating elements for the screenshots. It returns one object with a key per stage. If its `capture_blocks` key holds an `error`, the page still carries an earlier capture: reload and run it again.
3. **Write `capture.json`**, unedited: the `capture_blocks` object, plus `theme` from the `probe_theme` key and `positions` from the `shoot_prep` key. Check that it has the blocks the design will touch (the buy box with its add-to-cart item for a sticky bar; the block a new component sits next to). A missing block: reload, and run `capture.js` once more. Still missing: place the component next to the nearest captured block.
4. **Take the header screenshot.** The page is at the top with the header showing. Save a full-viewport screenshot as `shots/header.jpg` and add `"headerShot": "shots/header.jpg"`.
5. **Scroll and shoot.** Run `shoot_next.js`, then save a full-viewport screenshot under the name its result gives in `shot` (`s0.jpg`, `s1.jpg`, and so on). Repeat until a result has `last: true`. The script does the scrolling and keeps count on the page, so never write a scroll command by hand.
6. **Finish.** Run `shoot_next.js` once more. Its `done.shots` list goes into `capture.json` as `shots`. For each overlay in `overlays`, copy its list from `done.visibleAtScroll` onto it as `visibleAtScroll`.
7. **Put the page back.** Run `unshoot.js`, and reload when its result says `reloadAdvised`. A reload is always safe and is the complete reset.

What the result can tell you:

- **`probe_theme` says `contaminated: true`:** the browser is showing an unpublished Shopify theme. Say so in one line with the theme's name, and ask whether to switch to the live view or use this one. For the live view, open the surface with an empty `preview_theme_id` parameter and capture again. Record `theme` either way, and name the theme in `captureLine` when it was not the live one.
- **A hidden native component** (`overlays` entry `native-sticky-atc`) whose `visibleAtScroll` is false at every position is dormant: the theme ships it switched off. Record it as `dormantNative` in `context.json` and seed the design from it. One that becomes visible means the variation already exists on the page: stop, and say so in one line.
- **`signedIn: true`:** the browser is signed in to the store. Take extra care with the screenshot check above.
- **`positionsTotal` above the number of positions:** the page is longer than 20 screenfuls and the rest is not captured. Say so in `caveats`.

Size: the finished page must stay under 3.5 MB, and screenshots can't be shrunk here. That is about ten desktop screenshots. On a long page, stop the loop once the screenshots pass the area the test touches by two or three screenfuls, run `shoot_next.js` to its end anyway so the page state is clean, and list only the screenshots you kept in `shots`. Blocks below the last kept screenshot come out of `blocks`. The footer goes first.

## Snapshot

No script runs. Use the browser's ordinary controls.

1. Open the surface. Close a consent banner or popup with its decline or close control, never accept.
2. Save a screenshot at the top as `shots/s0.jpg`. Scroll down a little less than one screenful and save the next as `shots/s1.jpg`. Go on until the screenshots pass the area the test touches by a screenful or two. Eight is plenty.
3. Write `capture.json`:

```json
{
  "level": "snapshot",
  "url": "https://www.example.com/products/mini-cup",
  "shots": [
    {"file": "shots/s0.jpg", "role": "buybox", "text": "Mini Cup $14.00 Add to cart",
     "atc": {"x": 820, "y": 610, "w": 380, "h": 52, "label": "Add to cart"}},
    {"file": "shots/s1.jpg", "role": "description", "text": "Dishwasher safe. Holds 250 ml.", "trimTop": 96}
  ],
  "copy": {"title": "Mini Cup", "price": "$14.00", "atc": "Add to cart"},
  "siteCopy": ["Free shipping over $50", "30-day returns"]
}
```

- Everything on a shot is in that screenshot's own pixels.
- `text` is what the screenshot shows, typed from what you read on the page. `copy` and `siteCopy` are lines that are on the live page as written. The design's copy rules check against these, so type nothing that is not there.
- `atc` marks the add-to-cart button by eye, so the prototype's button and a sticky bar work.
- `trimTop` and `trimBottom` leave rows out: a sticky header repeated on a later screenshot, or the overlap with the next one.
- `bands` cuts one screenshot into several blocks at the rows you give (`[{"id": "gallery", "to": 520}, {"id": "buybox", "to": 926}]`), so a component can sit between two sections.
- `viewport.cssWidth` is the window's width in CSS pixels when the browser reported it. Without it one image pixel counts as one CSS pixel.
- Leave `tokens` out unless the colours and fonts were read from code. The builder uses neutral defaults.

There are no selectors and no measured positions at this level. Never write one into the design or the notes.

## A mobile prototype, or no capture

A browser screenshot is never shown in the phone frame, so a mobile prototype is always composed, and so is any prototype when the level is `none`. Set `composedFrom` in `capture.json`:

- `"composedFrom": "code"` when [the connection check](connections.md) found the store's repository or its live theme: the page is built block by block from that code at phone size ([build from code](build-from-code.md)). It needs source `tier1-codebase` or `tier2-live-theme`.
- `"composedFrom": "outline"` otherwise: a simplified page with the store's real pictures cropped from the desktop screenshots, and the real product names, prices, button labels and section order where they were read ([components](components.md), "A composed page"). The page says it is not a capture.

Take the desktop capture first whenever there is a browser, at the level the session allows. Its screenshots stay available to a composed page as crop sources, and its `copy` and `siteCopy` feed the copy rules. **A composed page shows the store's real pictures**: every product photo, hero image and logo a screenshot shows is cropped from it, never replaced with a grey box.

Keep `level` as the read actually reached and keep `shots` listed. Add `composedFrom`, and list the phone page's own `blocks` (`[{id, role?, text?, items?}]`), each drawn in `built/<id>.html`. With `composedFrom` set, the screenshots are not shown as the page; they only supply the crops:

```json
{
  "level": "snapshot",
  "composedFrom": "outline",
  "shots": [{"file": "shots/s0.jpg"}, {"file": "shots/s1.jpg"}],
  "blocks": [{"id": "header"}, {"id": "hero", "text": "Holiday sale"}, {"id": "picks", "text": "Most Popular Picks"}],
  "copy": {"title": null, "price": null, "atc": "Add to cart"},
  "siteCopy": ["Most Popular Picks"]
}
```

Setting the level to `none` when screenshots were taken throws the pictures away.

**A phone-width picture of the theme.** When a Shopify app in ChatGPT is signed in to this store and offers a screenshot of a theme page at phone width, take one of the live theme as it is, save it in `shots/`, and list it under `borrowed` (`{"name": "phone-reference", "page": "<path>", "file": "shots/borrowed-phone-reference.jpg", "note": "Live theme at 390 px, from the Shopify app"}`). Use it to check a composed page by eye and as a crop source. Only the live theme, unedited: never a theme with pending changes, and never duplicate, edit, commit or publish a theme for a prototype.

## Borrowed elements

When the variation reuses something the surface doesn't show but the store shows elsewhere (review stars from another product, a badge from the home page, express checkout buttons on the cart page), take it from where it is, after the surface's screenshots:

1. Open that page. At the scripted level run `settle.js`. Scroll the element into view with ordinary controls.
2. Save a full-viewport screenshot as `shots/borrowed-<name>.jpg`. At the scripted level run `unshoot.js` afterwards.
3. List it in `capture.json`: `"borrowed": [{"name": "<name>", "page": "<path>", "file": "shots/borrowed-<name>.jpg", "note": "<what it shows, and that it is what this browser was shown>"}]`.

The design then shows the element as a crop of that screenshot ([components](components.md), "Crops"). Nothing is cut out of the image file. A capture never adds to the cart to reach an element: something only a filled cart shows is borrowed only when the finder's cart read in this conversation already saw it and a screenshot was saved then; otherwise use a labelled placeholder and say so.

Branded and third-party parts are always borrowed or shown as a labelled placeholder, never drawn.

## Plan the slices

After `capture.json` and its screenshots are written, and again after any change to either:

```shell
python3 -B scripts/prototype/plan_slices.py prototype/<key>
```

It reads each screenshot's size, writes into `capture.json` where each block, the header and the product thumbnail sit, and prints how many screenshots there are and their size on disk, with a warning when the page would pass the limit. On an error it prints the reason and writes nothing: fix `capture.json` and run it again. `build_prototype.py` refuses a capture that has not been planned.

Write `captureLine` in `context.json` to say plainly what the page is: "Captured from the live page on <date> at desktop size", "Built from screenshots of the live page on <date>; positions are approximate", "Composed from the store's code at phone size; not captured from the live page", "A simplified phone-size page built from desktop screenshots of the live page on <date>; not a capture of the phone layout", or "A simplified outline of the page; not a capture" when no screenshot was taken.
