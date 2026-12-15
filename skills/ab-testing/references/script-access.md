# Script access: checking for it, and asking for it once

Read this the first time in a conversation that a step would run a script in the store's pages: the finder's site read, a prototype's capture, or the build's QA.

Running a script in a page is what lets this skill measure a page exactly, read its selectors, and show variation B before a test starts. Clicking, reading and screenshots work without it. In ChatGPT it has to be switched on by the person, and their organization can switch it off for everyone. This skill can't see those settings. It can only try, and ask.

The discovery, probe and failure rules are the ones in [the accessibility audit's execution reference](../../accessibility-audit/references/execution-and-review.md). This file says when to check, what to ask, and what happens when the answer is no.

## 1. Check

1. Discover the session's browser from the tools the session lists and their own documentation. That is reading, not running a command. Don't guess a method, and don't translate a tool name from another product.
2. Tell the person in one line that ChatGPT may ask them to approve opening <domain>, then open the store's homepage in a command that does nothing else. Wait for its result and confirm the tab is on <domain>.
3. Only then, tell the person in one line that ChatGPT may now ask for Developer Tools access on <domain>, and run that reference's minimal read-only probe as a second command, through the documented, approved way to run a script. A resolved call is not a success: read the returned URL and ready state. Opening the page and the probe never share a command: each raises its own approval, and two approvals open together cancel each other and end the turn. The approval rules are in [the runtime reference](../../querying-noibu-data/references/chatgpt-runtime.md).
4. **It works:** script access is on. Say nothing about it and carry on at the scripted level.
5. **An approval request that is "no longer active"** is not a no. Make the same request again, once. If it fails again, treat script access as not available for this conversation, don't show the prompt below, and carry on at the viewed level: the person already approved what they were shown, and asking them to change settings on top of a failed approval only confuses.
6. **It doesn't** (no such capability, a read-only evaluator only, the approval was declined, or the call fails): ask once, as below. A read-only evaluator is not script access: every script here clicks or changes the page.

The check is two browser commands, sent one after the other: open the page, then run the probe. Never one command that does both. Check once per conversation and reuse the result. A scheduled or unattended run never asks: it uses what its runtime has and says which level it reached.

## 2. Ask, once

Ask before the long work starts, not in the middle of it: in a find run, after the goal is known and before the opening line; for a prototype, before its capture; in a build, before QA starts.

Send this, as written, with the clause that fits the step, then a pick-one question:

> I can <read your store more precisely | make a closer copy of your page | show and check variation B before the test starts> if ChatGPT's browser is allowed to run scripts on <domain>. It isn't right now. To turn it on:
>
> 1. Use the ChatGPT desktop app. If you browse in Chrome, connect the ChatGPT Chrome extension.
> 2. In ChatGPT, open Settings, then Browser, then Developer mode, and turn on "Enable full CDP access". If the switch is missing or locked, your organization has turned it off.
> 3. Approve <domain> when ChatGPT asks.
>
> This gives ChatGPT deeper access to the browser, so turn it on only if you're comfortable with that. I can carry on without it.

Leave out a step that was verified as already done. Question: "Turn on script access for <domain>?" Options, as written:

- "I've turned it on": "Check again and use it."
- "Continue without it": "Carry on with what I can see. I'll say what I couldn't check."

Never switch a setting yourself, never suggest turning off an approval control, and never ask for a password or token.

## 3. After the answer

- **"I've turned it on":** discover the browser's capabilities again and run the probe again, once. If it works, carry on at the scripted level. If it still doesn't, say in one line what is still not available (for example "ChatGPT still isn't offering script access for this site") and carry on without it. Don't ask a second time.
- **"Continue without it", no answer, or a decline:** carry on without it. Don't offer it again in this conversation, including in a later prototype or build.
- **An approval the person declines later** is final for the run. Never work around it.

Record the outcome so a later step doesn't ask again: `run.siteRead.scriptAccess` in `page.json` is `"on"`, `"declined"` or `"unavailable"`. With no `page.json` yet, keep it in the conversation.

## 4. With no browser at all

A session that offers no browser can't open the store, so there is nothing to switch on and nothing to ask. This skill can't tell why there is none: it may be ChatGPT on the web or on a phone, or a workspace with the browser turned off. Carry on from Noibu data alone, record `scriptAccess` as `"unavailable"`, and say this once, as written, in an attended conversation:

> Open this in the ChatGPT desktop app to have the live site checked too.

Where it goes:

| Step | Where the line goes |
| --- | --- |
| The finder | One entry in `caveats`, and one line in the reply after the closing text: the board shows no notes |
| A prototype | In the first reply, after the sentence saying what the page was built from |
| The build's QA | In the hand-off, beside the verdict that nothing was checked |

Never say it in a scheduled or unattended run, where no one is there to switch, and never when a browser is present but scripts are off: that case gets the question above.

## 5. Without script access

Every step has a path that finishes without scripts, and says what it could not do:

| Step | Without script access |
| --- | --- |
| The finder's site read | The viewed level: what was seen on the page, with no selectors ([site read](finder/site-read.md)) |
| A prototype's capture | Screenshots stacked in order, with approximate positions ([capture](prototype/capture.md)) |
| The build's QA | The original page is checked on the preview. Variation B is not shown automatically: the hand-off gives the person the one line to paste in their browser's console to see it ([QA](build/qa.md)) |
