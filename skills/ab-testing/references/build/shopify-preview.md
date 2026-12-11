# The preview on a Shopify theme

Read this when the option includes a preview theme: "Preview on a Shopify theme", or the end-to-end run on a Shopify Online Store theme with the Shopify app able to write.

The preview is an unpublished copy of the live theme with the variation's files written into it. Shoppers never see it. It is built through the Shopify app in ChatGPT, signed in to this store by the person. Read that app's own workflow guides and tool documentation before using it, and use only what it documents. Don't guess a field, a query or a tool.

## Checking the Shopify app

Run this in the environment check. All of it is reading.

1. **Is it there, and is it this store?** Discover the app's tools. Read the store's details and confirm its domain matches the Noibu domain. Absent, not signed in, or another shop: `off`. Don't ask to connect it here.
2. **Is the store on a theme?** A headless storefront (Hydrogen or a custom front end) has no theme to preview: the option is not offered.
3. **Can it write themes?** Confirm from the app's documentation, and its schema lookup when it has one, that it can list themes, duplicate a theme, write a file into a theme and save it. All four: `write`. Reading only: `read`.

`read` is not a blocker elsewhere: it can still prove that code is live.

## Building the preview

1. **Room first.** List the themes and count them ("Room and reuse" below).
2. **Duplicate the live theme** (the one whose role is main) into a new unpublished theme named as below. Wait until it has finished processing.
3. **Start each file from the live theme's copy.** For every file in `build/<key>/changed/`, read the live theme's copy and compare it with `original/`. Identical: write the changed file. Different: the repository and the live theme have drifted, so make the same edit on the live theme's copy and write that. If the edit doesn't apply cleanly, stop and report that the change conflicts with the live theme. Never upload a stale file: on the preview it would hide other work that is live.
4. **Before every write, check the target again:** its role is unpublished, its name starts with `nb-ab `, and its id is the theme this build made or the person approved for reuse. Otherwise don't write.
5. **Write the files, then save them** to that theme as the app documents. Never call the app's publish action, on any theme.
6. **Verify.** Read the written files back from the preview theme and compare them with what was sent.
7. **The preview's address** is `https://<domain>/?preview_theme_id=<id>`. Shopify keeps the preview per browser, so put `preview_theme_id` on every address used in QA.
8. Record the theme's id, name, address and creation time in `state.json`.

**If the first write is refused** for lack of permission, the app can't write theme files on this store: record `read`, say so in one line, and go on with the next way to see the change. **If a call fails on sign-in,** that is a dropped connection: [run-modes.md](run-modes.md), "When the pick needs a connection".

## Naming

`nb-ab <flag key> PR<number>`, or `nb-ab <flag key> draft<test id>` when no pull request exists yet, shortened to Shopify's 50-character limit. If a pull request is opened later from the same build, keep the theme and name the pull request in the summary; don't rebuild.

A theme counts as this skill's preview only when its name starts with `nb-ab ` and it is unpublished. Never reuse, rename, write to or delete any other theme, and never the live one.

## Room and reuse

Shopify caps the theme library by plan ([platforms](../shared/platforms.md) has the numbers), and every preview uses a slot.

- **The store's plan limit** is Shopify's and can't be passed.
- **Three previews of this skill at once** is this skill's own limit, so previews don't quietly fill the library. The person can go past it.

When either limit is reached, list this skill's previews with each one's creation date, its test's status in Noibu and its pull request's state when known, then ask, with the reason in each option's description:

- "Create another preview anyway" (only under the plan limit): QA runs on an exact copy of today's live theme and nothing is deleted. Show the count afterwards.
- "Free a slot first": pick one of the listed previews, then "Deleting" below for that exact theme.
- "Skip the theme preview": nothing on the store changes; use the next way to see the change.

At the plan limit with nothing freed, give the list with the place in Shopify admin to delete one by hand, and go on with the next way to see the change.

**A preview for this flag key already exists** from an earlier build: ask before using it.

- "Reuse it": saves a slot and keeps a link people may already have. It was copied from the live theme on its creation date, so anything changed on the live theme since is missing from it. When reused, write every changed file again.
- "Make a fresh one": an exact copy of today's live theme. It uses another slot, and the old one stays until it is deleted.

Writing fixes again to the preview this build made needs no new question.

## Deleting

Ask before deleting a preview theme, at the room check or at the end of a build, with the reason in each option:

- "Delete it": frees a slot. Not needed once the code is live and the test is running. Deleting is permanent.
- "Keep it": useful to compare with the live store while the test runs. It stays unpublished and only costs a slot.

Delete only with a yes for that exact theme in this conversation, and only after reading the theme again right before the call and confirming the `nb-ab ` prefix, the unpublished role and the id. If the app can't delete themes, give the place in Shopify admin to do it by hand.
