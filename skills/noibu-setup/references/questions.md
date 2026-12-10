# Questions and connection check-ins

## Asking a choice

Every choice in the setup should take one click.

- Use the native user-question tool this session actually exposes (for example `request_user_input_async` with a question/options schema), with its own schema. Don't invent an API, switch modes to unlock a tool, or call an unavailable question tool.
- No native question tool → ask the same question in chat with the options as a short numbered list, and accept a number, the option's words, or anything else typed.
- Keep question text plain (no menu paths) and each option's description to one short phrase. Allow the host's typed-answer field where it offers one.
- Wait for an actual answer. A question being shown, or a preselected first option, is not an answer. Don't re-ask in a loop.

## Code host question (Step 5)

- question: "Where does your store's code live?"
- options, in this order: "GitHub" ("Connect GitHub"), "Bitbucket" ("Connect Bitbucket"), "Azure DevOps" ("Connect Azure DevOps"), "Skip" ("No code to connect, or do it later")
- If the tool allows fewer options, drop none: ask in chat with all four instead.
- **Reading typed answers:** "github enterprise" → GitHub; "ADO", "azure" → Azure DevOps; "no repo", "we edit it in Shopify", "don't know", "ask my developer", "later" → Skip; "gitlab", "self-hosted", "our agency has it" → something else. Skip follows SKILL.md Step 5 item 5; something else follows item 6.

## Connection check-in

Use this after every Connect action or install suggestion in the setup, instead of polling or asking the user to type "done".

1. Show the Connect action or install suggestion (only one the discovery actually returned; never claim one exists when it didn't), then straight away one question:
   - question: "<the one action, e.g. Connect GitHub and sign in.> Let me know when it's connected."
   - options: "It's connected" ("Carry on with the setup") and, except for Noibu, "Skip for now" ("Add it to the to-do list and move on")
2. **"It's connected":** discover the app's tools once, with no waiting and no retries.
   - Tools are there → run its proving read and use it for the rest of the step. A proving read that fails on authentication means the sign-in didn't finish: say so in one line and show the same Connect action again.
   - No tools in this chat → record it as **connected (confirmed by the user)**, say "<App> is connected." and take the step's path for an app that isn't available in this chat. Don't mention tools or loading. (Noibu is the exception: SKILL.md Step 1.)
3. **"Skip for now":** record "Connect <app>" as a to-do for the user and move on as the step describes for a missing connection.
4. **Typed answers:** "done", "connected", "ok" mean "It's connected"; "skip", "later", "not now" mean "Skip for now".
5. **Nothing to connect with** (discovery returns no app for this provider): say so in one line, record the to-do, and take the step's no-app path. Point to the ChatGPT app/plugin directory only as a last resort, never with menu paths.

## Sign-in check-in (browser)

Used by the release steps before any repo work in the browser.

- Leave the provider's sign-in page open in the browser this session controls, tell the user which browser it is if there's more than one (the desktop's built-in browser has its own sign-ins, separate from their Chrome), and ask one question: "Sign in to <provider> in the browser window I've opened." Options "I've signed in" / "Skip for now".
- "I've signed in" → re-check sign-in. "Skip for now" → record the step's to-do for the user and go to Step 7.
- Never type their credentials or one-time codes.
