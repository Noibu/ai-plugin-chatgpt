# What the prototype is built from

Read this at the start of a prototype's preparation. The best prototype is built from the store's own code, so before building, check what the session can read and offer once to connect what is missing. The check is required: `build_prototype.py` stops until `state.json` holds its result.

Run it once per conversation. A later prototype in the same conversation copies the result and asks nothing.

Reading code for a prototype is not writing a fix. The prototype is a picture of the idea that works when clicked, not variation code, and nothing here writes to a store, a theme or a repository.

## 1. Detect, without saying anything

- **Platform.** The platform Noibu returned for the domain, or the site read's result. "Shopify" here means a Shopify theme storefront. A headless Shopify store counts as not Shopify.
- **The store's code on a code host.** Find it the way [source access](../../../querying-noibu-data/references/source-access.md) describes under "Resolve the source" and "Finding the repository": a repository the person named, a source entry in the saved business context, then a search of every connected code host for the store's name, domain or theme. Connected means a repository was found and one read of it worked. A code host that is connected but holds no repository for this store counts as not connected.
- **The live Shopify theme through Noibu** (Shopify theme storefronts only). `noibu_list_store_themes` returns the theme with role `main`. Its files are read through a theme change, as source access describes under "Reading a Shopify theme": start a change titled `Prototype: <test title>`, search and read, and discard the change once the prototype is built. Starting a change edits nothing. Only one change can be open per store: if another is open, don't read through it and don't discard it; treat the theme as not readable for now and say so in one clause.
- **A Shopify app in ChatGPT** (Shopify only, optional). If the session has a Shopify app with theme tools that is signed in to this store, it is a second way to read the live theme's files, and its theme screenshot at phone width can serve as the phone reference ([capture](capture.md)). Use only its reads and its screenshot of the theme as it is. Never duplicate, edit, commit or publish a theme for a prototype.

Check each time. A person may connect something in the middle of a conversation, so never reuse an earlier "not connected" when a new prototype starts.

## 2. Pick the source

| Source | When | The page is built from |
| --- | --- | --- |
| `tier1-codebase` | The store's repository was found and read | The repository's templates and styles ([build from code](build-from-code.md)). On Shopify, cross-check against the live theme when it is readable |
| `tier2-live-theme` | Shopify theme storefront, no repository, and the live theme is readable | The live theme's files ([build from code](build-from-code.md)) |
| `tier3-screenshots` | Neither, or the person chose not to connect | Screenshots and what the browser showed ([capture](capture.md)) |

Every source also runs the reference capture when the session has a browser: it is the visual check for the first two and the whole page for the third.

A phone-size prototype needs the first or second source, because the browser can't show a page at phone width. Without either, a phone prototype is a simplified page composed from what was read, and the page says it is not a capture ([components](components.md)).

## 3. Offer once to connect what is missing

Only when the source is below `tier1-codebase`, and only once per conversation. One short message, then one pick-one question. The message, as written, naming what is missing:

> To build the prototype from your real code, I need <the link to your code repository / your Shopify store / both>. Without it I'll build it from screenshots of your live page, which looks right but doesn't use your code.

One question, by case:

- **No repository found (any store):** "What's the link to <domain>'s code repository?" with "Paste my repo link" and "Use screenshots for now".
- **Shopify, the live theme is readable, no repository:** "Is your theme's code kept in a git repository (GitHub, GitLab, Bitbucket, Azure DevOps)?" with "Yes, connect it" and "No, we edit the theme in Shopify". The second answer is `tier2-live-theme` and is never asked again.
- **Shopify, the live theme is not readable, no repository:** "Connect your Shopify store and your code so the prototype matches your real pages?" with "Connect both", "Connect Shopify only" and "Use screenshots for now".

After the answer:

- A repository link: verify one read of it. If the read is refused, say in one line that this account can't open that repository and ask once whether to connect an account that can or use screenshots. If no code host is connected, offer ChatGPT's own install suggestion for that host, as source access describes, and wait for "connected".
- "Paste my repo link" picked with no link: reply "Paste the link to your repository." and wait.
- Connecting Shopify: when `noibu_list_store_themes` returned no live theme, say in one line that Noibu can't read this store's theme. If ChatGPT offers a Shopify app, suggest it, and check again once the person says it is connected.
- "Use screenshots for now", a decline, or no answer: continue with the best source available, say which in one clause ("I'll build this one from screenshots."), and don't ask again in this conversation.

Never ask for a token or a password. Someone who connects code later in the conversation gets the better source on the next prototype or rebuild.

## 4. Record the result

Write the `connections` block into `prototype/<key>/state.json` before the capture, even when nothing was asked. [The prototype overview](README.md) gives the block's fields. The builder stops with a message when the block is missing.
