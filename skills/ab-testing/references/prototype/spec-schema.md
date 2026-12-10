# The design spec (`prototype-spec.json`)

The design spec is what gets edited. A change the person asks for becomes typed patch ops on it, and [`validate_spec.py`](../../scripts/prototype/validate_spec.py) checks every version before anything is built. Never write `prototype-spec.json` by hand: use `validate_spec.py init | apply | restore | undo | confirm`.

```json
{
  "schema": "noibu.ab-prototype-spec/1",
  "testRank": 1, "origin": "finder", "surface": "product", "viewport": "desktop",
  "specVersion": 3,
  "variations": [
    {"key": "B", "name": "Sticky bar after scroll", "implementation": "native",
     "components": [
       {"type": "sticky-bar", "id": "bar1",
        "trigger": {"mode": "after-buybox"}, "position": "bottom",
        "show": {"image": false, "title": true, "price": true, "variant": false, "quantity": false},
        "cta": {"label": "inherit", "style": "inherit", "width": "auto", "action": "proxy-click", "target": "buybox.atc"},
        "style": {"background": "inherit", "border": "top", "shadow": true},
        "avoid": ["chat"]}
     ]}
  ],
  "editLog": [
    {"v": 1, "by": "skill", "summary": "Initial design from the recommendation.", "date": "…"},
    {"v": 2, "by": "user", "utterance": "show it from the first screen",
     "ops": [{"op": "set", "path": "variations[B].components[bar1].trigger.mode", "value": "from-load"}],
     "summary": "Bar now shows from the first screen.", "date": "…"}
  ],
  "confirmed": false
}
```

- `surface` is the test's `surfaceTemplate` (home, collection, product, search, cart, checkout).
- `viewport` is `mobile` or `desktop`: the frame the prototype is shown in, which is the size the test targets. It is not the size of the browser window the page was captured in. A `mobile` design needs a composed page (`composedFrom` in `capture.json`, see [capture](capture.md)), because a browser screenshot is never shown in the phone frame. The script rejects a mobile design on a page shown from screenshots.
- Variation keys are B, C, D. A is always the control and is never in the spec. At most three variations.
- Optional top-level fields: `scenarios` (`[{label, action}]`, action `add-to-cart`, `reset-cart`, `top` or `scroll:<blockId>`) and `checkoutLocked: true` when the platform's checkout accepts no custom code (Shopify), which rejects a checkout surface.

## Seed (`seed.json`, for `init`)

`{"testRank", "origin", "surface", "viewport", "variations": [...], "scenarios"?, "checkoutLocked"?}`: the same variation shape, with `name` set to the test's `variationName`. `viewport` is required.

## Component props

| Component | Prop | Allowed | Default |
|---|---|---|---|
| `sticky-bar` | `trigger.mode` | `from-load`, `after-buybox`, `after-scroll-px`, `after-scroll-pct` | `after-buybox` |
| | `trigger.value` | whole number (pixels, or 0–100 for a percentage) | 0 |
| | `position` | `bottom`, `top` | `bottom` |
| | `show.image/title/price/variant/quantity` | true / false | title and price true |
| | `cta.label` | `inherit` or merchant text (copy rules) + `cta.source`, optional `cta.claimCheck` | `inherit` |
| | `cta.style` | `inherit` or `{background, color, radius}` | `inherit` |
| | `cta.width` | `auto`, `full` | `auto` |
| | `cta.action`, `cta.target` | `proxy-click`, `buybox.atc` only | |
| | `style.background` | `inherit`, `light`, `dark`, a hex color | `inherit` |
| | `style.border` | `none`, `top`, `bottom` | `top` |
| | `style.shadow` | true / false | true |
| | `avoid` | `["chat"]` or `[]` | `["chat"]` |
| `move-block` | `blockId`, `anchorId` (ids from `capture.json`), `placement` (`before`, `after`) | | required |
| `insert-block` | `anchorId`, `placement`, `kind` (`text`, `badge`, `banner`), `text`, `source` (`site-copy`, `user`), optional `claimCheck` | | required |
| `replace-copy` | `itemId`, `text`, `source`, optional `claimCheck` | | required |
| `custom` | `placement` | `{mode: replace, blockId}`, `{mode: insert, anchorId, position: before \| after}`, `{mode: overlay, position: bottom \| top \| center \| bottom-right \| bottom-left}` | required |
| | `render` | `html` or `shot` | `html` |
| | `html`, `css`, `js` | authored markup, its CSS (scoped by the builder), a script body run as `function (root, NB)`; 60 KB together at most | `html` required for `html` |
| | `img` | for `shot`: a screenshot listed in `capture.json`, as `"<shot>"` (the whole screenshot) or `"<shot>,x,y,w,h"` (a region, in that screenshot's own pixels) | |
| | `trigger` | overlays: `{mode}` as for the sticky bar, plus `cart-not-empty` | `from-load` |
| | `copy` | `[{text, source: site-copy \| user \| skill, claimCheck?}]`: every visible text not on the page | |
| | `describe` | one sentence of what the shopper sees | required in practice |

`claimCheck` is `{"accurate": true, "where": "<where it appears on the site>"}`, written only after the person answered the copy question ([the edit engine](edit-engine.md), "Copy rules").

A screenshot's id is its file name without the extension (`s0`, `header`, `borrowed-express`), or the `id` given on its entry in `capture.json`. [Components](components.md) gives the `{crop:…}` placeholder that shows part of a screenshot inside `html`.

## Patch ops

Paths use ids in brackets: `variations[B].components[bar1].trigger.mode`. A list item is found by its `key` (variations) or `id` (components).

| Op | Shape | Effect |
|---|---|---|
| `set` | `{"op": "set", "path": "…", "value": …}` | sets a prop (objects replace the whole prop) |
| `add` | `{"op": "add", "path": "variations[B].components", "value": {…}}` | appends to a list (a component, or a variation to `variations`) |
| `remove` | `{"op": "remove", "path": "variations[B].components[mv1]"}` | removes a list item or a prop |
| `move` | `{"op": "move", "path": "variations[B].components[mv1]", "to": 0}` | reorders a list item |
| `copy-variation` | `{"op": "copy-variation", "from": "B", "key": "C", "name": "…"}` | duplicates a variation ("show me two options") |

Write the ops to `prototype/<key>/ops-<n>.json` in the task's output location and run:

```shell
python3 -B scripts/prototype/validate_spec.py apply prototype/<key> prototype/<key>/ops-<n>.json --utterance "<the person's words>" --summary "<one plain sentence>"
```

## Commands

| Command | Does | Writes |
|---|---|---|
| `init <dir> <seed.json> [--summary "…"]` | checks the seed and makes it version 1 | `prototype-spec.json`, `spec-history/v1.json`, `state.json` (`state: "editing"`, `version`) |
| `validate <dir>` | checks the current spec | nothing |
| `apply <dir> <ops.json> --utterance "…" --summary "…"` | applies the ops as one new version | the spec, `spec-history/v<n>.json`, `state.json` |
| `undo <dir>` / `restore <dir> <N>` | restores the previous version, or version N, as a new version | the same |
| `confirm <dir>` | marks the design confirmed | `prototype-spec.json` and `spec-final.json` (`confirmed: true`, `confirmedAt`), `state.json` (`state: "confirmed"`) |

Success prints one line, `ok v<n>: <summary>`, and exits 0. A broken rule prints one line, `rejected: <reason>`, exits 2 and writes nothing. After every success, run [`build_prototype.py`](../../scripts/prototype/build_prototype.py) on the folder again.

## What `validate_spec.py` checks

Schema and enums; no prop outside the schema; component in the library; unique ids; at most three variations; block and item ids exist in the capture; a mobile design only on a composed page; the sticky bar's page has an add-to-cart button; the bar's button only proxies the page's button; copy sources and claims; no links, scripts or markup in copy; `custom` html and css without scripts, frames, forms, handlers or external URLs; `custom` js without requests, storage, cookies, navigation or eval; every visible text declared or on the page; every `{crop:…}` and every `shot` image names a listed screenshot and a region inside it; no payment fields or price changes; a checkout surface only where the platform allows it; button text contrast of at least 4.5:1 and a button that stands out from its bar; at most 25 versions.
