# The edit engine (typed changes while a prototype is being edited)

Every message the person types while a prototype's `state.json` says `editing` comes here, unless it is one of the phrases [the prototype overview](README.md) handles first. One message is one version, even with several changes in it.

Sentences marked "as written" and question text in this file are fixed wording. A pick-one question follows the shared convention: ask by calling the session's native user-question tool when one is exposed, and then write neither the question nor its options in chat. Only when there is no such tool, or its call fails, write the question and every option with its description in chat. The question's text alone is never sent. Then wait as [runtime](../../../querying-noibu-data/references/chatgpt-runtime.md) says under "Questions": a native prompt closes when the turn ends, so the turn stays open until the answer arrives. Never pick for the person.

## 1. Classify

| Class | Examples | Action |
|---|---|---|
| Design edit | "make the bar black", "move it to the top", "drop the price", "bigger button", "put reviews above the description" | steps 2 to 5 |
| Question | "what happens on desktop?", "does it cover the chat?" | one or two sentences from the spec and the capture; no rebuild |
| Confirm | "looks good", "that's the one" | the confirm step in [the prototype overview](README.md) |
| Navigation | "undo", "go back to version 2", "start over", "show me two options" | section 6 |
| Share or feedback | "send this to my team", "what did they say" | [delivering and sharing](deliver.md) |
| Test-level change | "measure checkout instead", "target desktop too", "rename it" | a change to the test, not the design: [the prototype overview](README.md) |
| Different test | "actually test the cart page" | leave the loop: [the prototype overview](README.md) |

## 2. Resolve the target

Read the message against the spec and the capture. "The bar", "it" and "the button" mean the most recently edited component unless the message names another. Block names come from `capture.json` roles and text ("the reviews", "the description"). Colors map to the store's own tokens first (`tokens.atc.bg`, `tokens.text.color`, `tokens.bg`), named colors next, hex last.

Ask one clarifying pick-one question only when two readings build visibly different things ("make it bigger": the bar or the button?). Otherwise pick the likelier reading and state the assumption in the reply.

## 3. Map to ops (seed phrases)

| The person says | Ops |
|---|---|
| "show it from the first screen", "always visible" | `set trigger.mode = from-load` |
| "only after they scroll past the button" | `set trigger.mode = after-buybox` |
| "after they scroll halfway" | `set trigger = {mode: after-scroll-pct, value: 50}` |
| "put it at the top" | `set position = top` |
| "make it black / dark" | `set style.background = dark` and `set cta.style = {background: <light store color or #ffffff>, color: <ink>}` so the button contrasts |
| "make it white / light" | `set style.background = light` (keep `cta.style: inherit` when the page's button is dark) |
| "match the site" | `set style.background = inherit`, `set cta.style = inherit` |
| "drop the price" | `set show.price = false` |
| "add the product photo" | `set show.image = true` |
| "add the quantity" / "show the size" | `set show.quantity = true` / `set show.variant = true` |
| "full width button" | `set cta.width = full`, and `set show.title = false` when the title cannot fit beside it |
| "say 'Add to bag'" | `set cta.label = "Add to bag"`, `set cta.source = user` |
| "use the site's wording" | `set cta.label = inherit` |
| "no shadow" / "no border" | `set style.shadow = false` / `set style.border = none` |
| "show two versions", "try one at the top too" | `copy-variation B → C`, then the edit on C only |
| "move the reviews above the description" | `add` a `move-block` with ids from the capture |
| "add the free shipping line under the button" | `add` an `insert-block` with the exact line from the site, `source: site-copy` |
| "change the button to 'Buy now'" | `replace-copy` on the `atc` item (or the bar's `cta.label` when the edit is about the bar), `source: user` |
| any change to a `custom` component ("make the reminder bar black", "show the cart total too", "use a drawer instead") | `set` its `html` / `css` / `js` / `placement` / `trigger` to the rewritten values (rewrite the whole field, keep the store's tokens), update `copy[]` and `describe` |
| a change no library prop covers on a library component ("make the sticky bar show reviews") | `remove` the library component and `add` a `custom` one that reproduces it plus the change |
| a new idea within the same test ("also add quick add on the cards") | `add` a `custom` component to the same variation |

Nothing the person asks for is out of reach of the prototype: what isn't a library prop is a `custom` edit ([components](components.md)). Only the copy rules and the blast-radius rules below can refuse an edit.

Write the ops file and run `validate_spec.py apply` ([the design spec](spec-schema.md), "Patch ops") with the person's words as `--utterance` and one plain sentence as `--summary`.

A `replace-copy` needs something to change on the page. On a page shown from screenshots it is the captured item with that id. On a composed page it is the element marked `data-nb-item="<itemId>"` in `built/<block>.html` (the add-to-cart button, marked `data-role="atc"`, is item `atc`). The builder stops with a message when neither exists.

## 4. On a rejection

The script prints `rejected: <reason>` and writes nothing. Reply in one or two lines: the rule in plain words and the closest allowed design ("I can't add “only 3 left”: the store doesn't show a stock count, and the prototype never adds urgency. I can keep “Buy now” on its own."). Build nothing.

## 5. On success

1. Rebuild with [`build_prototype.py`](../../scripts/prototype/build_prototype.py). If it prints `not built: <reason>`, fix what it names, or undo the version and say why in one line.
2. Deliver the new version as a file ([delivering and sharing](deliver.md)).
3. Reply with what changed and any assumption, the link "Open the HTML prototype" on its own line, then this line, as written: "Anything else to change?"

After 8 edits by the person the script appends `(suggest confirming)` to its output. Add this to the reply once, as written: "If this is the one, say "I'm happy with this design"."

## Copy rules

- `cta.label: inherit` (the page's own wording) is the default and the recommended state.
- Text the person types is accepted as `source: "user"` and logged. It is recorded with the design as copy supplied by the merchant.
- Text marked `source: "site-copy"` must appear on the captured page.
- Never invent claims, thresholds, discounts, urgency or scarcity. Urgency and stock claims ("only 3 left", "selling fast", "ends tonight") are rejected unless the page already shows them.
- Other factual-looking text the person types (a number, a price, "free", a guarantee) needs one question first, as written: "Is “<text>” accurate, and where does it appear on your site?" On a yes with a place, add `claimCheck: {accurate: true, where}` to the op and apply. On a no, drop it.
- Pre-order, sold-out and variant-gated products: the bar reflects the page's own state, because its button stands in for the real one.

## Blast radius (these reject edits)

[The platform restrictions](../platform-restrictions.md) apply to the prototype too: no checkout or anything past the cart, no cart logic, prices, discounts, inventory or variant logic, no product-specific values hardcoded into shared templates, no third-party scripts, nothing outside the tested element. Name the rule in plain words and offer the nearest allowed design.

## 6. Navigation

- "undo": `validate_spec.py undo <dir>` restores the previous version as a new one.
- "go back to version N": `validate_spec.py restore <dir> N`. History is never deleted.
- "start over": `validate_spec.py restore <dir> 1`, then say the design is back to the first version.
- "show me two options": `copy-variation` (C, then D; never more than three variations).
- At 25 versions the script stops accepting edits: ask the person to confirm or start over.
- A design edit after a confirm puts `state` back to `editing`. The script does this, and the design must be confirmed again before it is recorded.

Each of these is a new version: rebuild and deliver as in step 5.
