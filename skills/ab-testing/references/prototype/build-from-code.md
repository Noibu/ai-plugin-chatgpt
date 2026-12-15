# Building the page from the merchant's code

Read this when [the connection check](connections.md) chose `tier1-codebase` (the store's repository) or `tier2-live-theme` (the live Shopify theme). Reading code here is reading only: nothing is written to a repository, a theme or a store.

Two cases use it:

- **A desktop prototype on a scripted capture.** The screenshots are the page. A block can be drawn from code instead, when its built version looks the same as its screenshot. Any block that doesn't match stays a screenshot, so the person never sees a broken block.
- **A mobile prototype.** A browser screenshot is never shown in the phone frame, so the whole page is composed from code (`"composedFrom": "code"` in `capture.json`). There is no screenshot to fall back to, and the page says it was composed and not captured.

Sources:

- **Repository, Shopify:** the theme in the repository, cross-checked against the live theme's files when those are readable.
- **Repository, any other stack** (BigCommerce Stencil or Catalyst, Magento, SFCC, headless React or Next.js, custom): the templates and components that render the surface, and the stylesheets they load. Where markup is assembled in the browser, compose it from the component's template plus the values the capture read. A block that can't be reproduced stays a screenshot on desktop, and is left out or outlined on mobile.
- **Live Shopify theme:** the theme's files, read the way [the connection check](connections.md) describes.

Time budget: about five minutes. When it runs over, stop and ship what is ready.

## 1. Locate

From each block's `selector`, custom element names, class names and visible text in `capture.json`, find the files behind it. Shopify: `templates/<surface>.json`, its sections, blocks and snippets, and the CSS assets (`assets/*.css`, section `{% stylesheet %}` blocks). Other stacks: the page template or route component for the surface, the components it renders, and their stylesheets.

Search and read with the connected source's own search and file reads ([source access](../../../querying-noibu-data/references/source-access.md)). Never use a write, edit, commit or publish tool for a prototype.

Record in `prototype/<key>/context.json`:

- `codeRefs[]`: `{kind: "native-component" | "insertion-point" | "styles" | "template", path, symbol, purpose, lines}` for each file that matters to the variation.
- The base: repository, branch and commit (or theme name, id and role) and the time read.

When both the repository and the live theme are readable, compare the located files. A difference goes into `caveats` ("The repo's main branch differs from the live theme in <file>").

A dormant native component with the same purpose (a theme that ships a sticky add-to-cart element, hidden) is a `native-component` entry. Pre-fill the seed from its real settings and set `implementation: "native"`.

## 2. Compose

Write `prototype/<key>/built/<blockId>.html` per block: static HTML from the real markup, with template logic (Liquid, Handlebars, JSX, ISML, PHTML) resolved by hand using the values read from the live page (title, price, images, copy, option labels).

- No theme JavaScript, no tracking, no consent or chat widgets, no `<script>`, `<link>`, frames or inline handlers. `build_prototype.py` refuses a file that would load or run something, and names what it found.
- The add-to-cart button keeps its label and carries `data-role="atc"`, so the prototype drives it. An element whose label the design changes carries `data-nb-item="<itemId>"`.
- Copy only text, prices and images that are on the live page, and only what the template needs.
- Images are crops of the screenshots, `{crop:<shot>,x,y,w,h}` ([components](components.md), "Crops"), or small data URIs. Never a remote URL.
- Fonts as data URIs only when the files are readable and small. Otherwise map to the nearest web-safe family and note it in `caveats`.
- For a mobile page, resolve the markup as the theme renders it at phone width: follow the stylesheet's small-screen rules, the mobile variants of sections, and the order the template stacks blocks in. Name each file after its block id in `capture.json`. A block with no file is left out, and the builder says which.

Then the CSS. Put the theme's stylesheets the blocks use into the prototype folder and prune them:

```shell
python3 -B scripts/prototype/prune_css.py prototype/<key> prototype/<key>/built/<theme>.css [<more.css> ...]
```

It writes `built/styles.css` with only the rules the built blocks use. `build_prototype.py` scopes that file to the code-built blocks, so it can never style the page around them, and removes anything it would fetch (imports, remote fonts and images), saying how many.

## 3. Compare with the screenshots, by eye

There is no automatic comparison. You look.

**Desktop, on a scripted capture:**

1. Mark the blocks you built: `python3 -B scripts/prototype/plan_slices.py prototype/<key> --code <blockId>,<blockId>`.
2. Build the page: `python3 -B scripts/prototype/build_prototype.py prototype/<key>`. Before a design exists this builds the page with no variation, which is what you want here.
3. Open `index.html` the way the session can show a local page, and compare each code-built block with the screenshot of the same block in `shots/`: same layout, same order, same text, same button, nothing missing, nothing overlapping.
4. Give a block that differs up to two repair passes. Then run `--code` again listing only the blocks that match. The rest go back to their screenshots. `--code none` puts every block back.

If the session has no way to look at a built page, don't draw blocks from code on a desktop capture: run `--code none`, keep the screenshots, and keep `codeRefs` for the notes. An unchecked code block is worse than a screenshot.

`plan_slices.py --code` records what was decided in `capture.json`: `codeCheck` (`by: "eye"`, the blocks drawn from code, the built blocks left as screenshots) and `liveMatchesRepo` (the share of built blocks that matched).

**Mobile, composed from code:**

Build and look at the page in the phone frame. Check the content against the desktop screenshots (the same product, price, button, sections) and the layout against the theme's small-screen rules. If the session has a phone-width picture of the theme ([capture](capture.md)), compare with that. Otherwise the layout is unchecked against the live phone page: the page already says it was composed and not captured, and the caveats say it too.

## 4. When the code doesn't match what is live

If fewer than 80% of the built blocks match their screenshots, the code may not be what the store runs (an unmerged branch, or a theme published from somewhere else). Say so in one line and ask once, as a pick-one question: use the session's native user-question tool when one is exposed, and then write neither the question nor its options in chat. Only when there is no such tool, list the same options in chat. Then wait.

- `Use screenshots for those blocks (Recommended)`
- `Read the live theme instead` (only when the live theme is readable)

## 5. Stamp it

In `context.json`:

- `builtFrom`, one line. Desktop: `Built from <repo>@<sha7> on <date> and compared by eye with screenshots of the live page.` Mobile: `Composed from <repo>@<sha7> on <date> at phone size. Not captured from the live page.` For the live theme, name it instead: `Built from the live theme "<name>" on <date> …`.
- Put the same line in `captureLine`.

`build_prototype.py` records the short form itself in `state.json` (`builtFrom`: `code`, `screenshots` or `outline`). It refuses a page drawn from code when `state.json` says no code source was connected.

The design spec stays what gets edited: the variation's components are drawn by the prototype on top of the built page. The store's files are never edited for a prototype. The confirmed design and `codeRefs` are recorded for the build.
