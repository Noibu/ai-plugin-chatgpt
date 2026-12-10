# Noibu plugin for ChatGPT

This repository is the plugin package Noibu ships for ChatGPT: ten skills, the Noibu MCP connection and the plugin manifest. The skills are instructions ChatGPT's model reads at run time, so most changes here are prose changes that behave like code changes. `README.md` covers installation, what each skill does and the release process.

A `CLAUDE.md` in the home folder describes a different repository, Noibu's Copilot Cowork plugin. Its limits and checks (20 companion files, `card.py`, `manifest.json`, Adaptive Cards) don't apply here.

## How ChatGPT differs from Claude as a host

The skills were ported from Noibu's Claude plugin. The file format is the same (`SKILL.md` with `name` and `description`, plus `references/`, `scripts/`, `assets/`). These are the differences that decide most design questions.

- **No Claude tools exist.** `AskUserQuestion`, `ToolSearch`, `TaskCreate`, `show_widget`, `sendPrompt`, `mcp__…` names and Claude's two browsers mean nothing in ChatGPT. A skill here never names a host tool. It says to discover what the session offers, read that capability's own documentation, and not guess an equivalent.
- **No slash commands.** A skill is invoked with `@skill` in ChatGPT, `$skill` in Codex, or implicitly when the request matches its `description`.
- **Each skill has `agents/openai.yaml`**: display name, short description and the Noibu MCP dependency. Copy one from an existing skill.
- **Only names and descriptions are in context at the start**, inside a budget of about 2% of the context window. Past it, descriptions are shortened or skills are dropped. Keep a description to the workflow and its triggers, near the length of the existing ones (about 200 characters).
- **Browser capability varies** by surface, plan and workspace. Clicking and screenshots don't imply that a skill can run JavaScript in a page, change the DOM or CSS, or emulate a phone. Those need to be explicitly supported and approved, and a read-only evaluator stays read-only. Every browser step needs a path that finishes without it.
- **Cards are native inline visualizations** built by `skills/querying-noibu-data/scripts/build_presentation.py`. A button sends a structured `NOIBU_ACTION` request into the conversation. The handler checks it against the original evidence before acting; a click alone authorizes nothing.
- **Skills can link to each other's files** with relative paths (`../querying-noibu-data/references/…`). OpenAI's documentation doesn't mention this; the shipped skills rely on it.
- **The model speaks in its own words.** Skills here don't prescribe word-for-word replies, quiet modes or task lists, and the model never quotes or names a skill file to the user.
- **Connecting Noibu is native.** The plugin's Connect flow handles sign-in, and `noibu-setup` is the onboarding skill named in `plugin.json`. A skill carries no connection-check block of its own.
- **Saving and scheduling are ChatGPT's**: Pages, Sites and native scheduled tasks, through the references in `querying-noibu-data`.

OpenAI's documentation (read in December 2026) gives no size or file-count limits for a skill, and doesn't say where bundled scripts run. The existing `SKILL.md` files are 2,000 to 8,000 characters, and scripts use only the Python standard library. Treat both as the working convention.

## How the skills fit together

`querying-noibu-data` is the shared layer. Every other skill links to it and doesn't repeat it.

| File in `skills/querying-noibu-data/` | Holds |
| --- | --- |
| `SKILL.md` | Store resolution, query limits, call metadata (`rationale`, `skill`, `skillStep`, `skillVersion`), how to talk to the user |
| `references/chatgpt-runtime.md` | ChatGPT-specific behaviour: output, files, browser, cart walkthroughs, scheduling, optional integrations |
| `references/presentation.md`, `presentation-contract.md`, `presentation-actions.md` | The board: what each report shows, the input the renderer accepts, how each button's action is handled |
| `references/source-access.md` | The rule that a fix is written only from the merchant's connected and verified source |
| `references/scheduling-delivery.md`, `connected-dashboard.md`, `site-permissions.md` | Scheduled reports and saved Sites |

Put a rule about ChatGPT's behaviour or a Noibu tool in that skill, once. A topical `SKILL.md` is a short list of steps, each linking the reference to read at that step.

The skill name is wired into code. `build_presentation.py` keeps a fixed list of workflow names, imports `skills/ab-testing/scripts/validate_candidates.py` by its folder path (and still accepts the retired name `ab-test-opportunity-finder` as an alias), and has per-skill schedule wording, as does `assets/presentation/actions.js`. Renaming, adding or removing a skill means changing those two files, the table in `README.md`, and any `defaultPrompt` in `plugin.json` that depends on it.

## Rules for skill text

- Writes need a request. Drafts, tickets, pull requests, theme previews, schedules, sends and test lifecycle changes happen only when the user asks for that action, and a report or recommendation never performs one as a side effect.
- After a write that timed out, read the existing objects before retrying. Duplicate drafts are possible.
- A link to Noibu comes from a tool result or a verified id, following `references/console-urls.md`. No link otherwise.
- Null or missing data is not zero and is not a finding.
- Keep measured fact, correlation and hypothesis apart.
- Never save customer data into the skill folder. Runtime files go in the task's output location.

## Check a change

There is no test suite. Run these from the root after changing a skill.

```shell
# SKILL.md sizes, for comparison with the existing ones
wc -c skills/*/SKILL.md

# Every skill has agents/openai.yaml: expect no output
for d in skills/*/; do [ -f "$d/agents/openai.yaml" ] || echo "$d"; done

# The README table lists every skill folder: expect no output
diff <(grep -o '^| `[a-z-]*`' README.md | tr -d '|` ' | sort) <(ls skills | sort)

# Scripts still parse (this writes no __pycache__, unlike py_compile)
python3 -c "import ast,sys; [ast.parse(open(f).read(), f) for f in sys.argv[1:]]" skills/*/scripts/*.py && echo ok

# Every relative link in a skill resolves: expect "broken links: 0"
python3 - <<'EOF'
import re, pathlib
bad = 0
for md in pathlib.Path('skills').rglob('*.md'):
    for target in re.findall(r'\]\(([^)#\s]+)(?:#[^)]*)?\)', md.read_text()):
        if '://' in target or target.startswith('mailto:'):
            continue
        if not (md.parent / target).exists():
            bad += 1
            print(f'{md}: {target}')
print('broken links:', bad)
EOF

# No Claude host tools named in a skill: expect no output
grep -rnE "AskUserQuestion|ToolSearch|TaskCreate|TaskUpdate|show_widget|sendPrompt|mcp__|browser_batch|javascript_tool|SuggestConnectors|SearchMcpRegistry|/noibu:" skills --include='*.md'

# The A/B prototype's design validator passes its own tests: expect "0 failures"
python3 -B skills/ab-testing/scripts/prototype/validate_spec.py selftest | tail -1

# The A/B walkthrough scripts match their sources and parse: expect "up to date" and no errors
python3 -B skills/ab-testing/scripts/walkthrough/build.py --check
for f in skills/ab-testing/scripts/walkthrough/*.js; do node --check "$f" || echo "$f"; done

# The A/B example page builds into a valid hand-off: expect "wrote ..." (uses a temp folder)
d=$(mktemp -d) && python3 -B skills/ab-testing/scripts/build_page.py --example > "$d/page.json" && python3 -B skills/ab-testing/scripts/build_page.py "$d/page.json" | head -1
```

These show the package is well formed. They don't show that a skill works: only a run in a ChatGPT workspace does. Say plainly when a change is untested there.

## Release

- A pull request that changes `plugin.json`, `mcp.json`, `assets/` or `skills/` must raise `version` in `plugin.json` above the latest release, or the Version Check workflow fails it.
- A merge to `main` that changes those paths publishes a GitHub release with `noibu-chatgpt.zip`.
- The zip is a `git archive` of `main` with `.github` removed, so every committed file ships. A half-ported skill folder on `main` reaches customers.
- There is no `.gitignore`. Don't commit `.DS_Store` or `__pycache__`.

## In progress: porting `ab-testing` (remove this section when stage 3 has shipped)

`ab-testing` is being ported from Noibu's Claude plugin in three stages. Each stage is one pull request with its own version, tested in a ChatGPT workspace before the next starts. The untouched Claude source (84 files) is on the local branch `ab-testing-claude-source`, at commit `a386cef`. Read a source file with `git show ab-testing-claude-source:skills/ab-testing/<path>`.

| Stage | Covers | State |
| --- | --- | --- |
| 1 | The finder, the board, creating a draft. Replaces `ab-test-opportunity-finder`, which is deleted | Written as version 1.3.0 (local snapshot `refs/snapshots/stage-1`, a tree, not a commit). The user ran it in ChatGPT as a whole plugin on 9 December 2026: the questions, the board and the one-test route worked. Create and scheduling not yet confirmed |
| 2 | An interactive prototype of the variation, published as a private Site. Adds a **Preview test** button | Written on `add-new-ab-testing` as version 1.4.0, in the same working tree as stage 1. Not yet run in a ChatGPT workspace |
| 3 | The build: variation code, pull request or Shopify preview theme through a Shopify connector, QA, start. Adds **Automate the implementation** | Not started |

Decisions the user made in December 2026. Don't reopen them:

- One skill named `ab-testing`. The old name stays only as an alias: in `build_presentation.py`, in the validator (which still accepts schema `noibu.ab-candidates/2`), and in the first lines of the skill.
- Where the two finders disagreed, the Claude rules won: a domain not receiving data ends the run, and thin traffic (under about 15,000 sessions in 30 days) widens the window to 90 days automatically.
- For a cart or checkout goal, an attended run adds one item to the cart without asking and restores the cart line by line. It never clears a cart. A scheduled run never touches the cart.
- The site read has three levels: scripts where approved script execution already exists, otherwise viewing the page, otherwise Noibu data alone. The finder never asks the person to switch on Browser Developer mode.
- Key merchant-facing lines keep the Claude wording. A skill file marks them as fixed wording, and `querying-noibu-data/SKILL.md` allows that exception to "speak in your own words".

How stage 1 is put together:

- The model writes `page.json`. `skills/ab-testing/scripts/build_page.py` validates it and writes `candidates.json` (schema `noibu.ab-candidates/3`), `report.json` and `drafts-table.md`. `build_presentation.py` renders the board from the last two. The same `page.json` always gives the same files.
- `scripts/walkthrough/*.js` are generated from `src/` by `build.py`. Edit `src/` and rebuild. `src/`, `build.py` and this file are kept out of the release zip by `.gitattributes`.
- The schema has no build fields yet. Add them with stage 3.

Still to test in a ChatGPT workspace for stage 1: the skill triggers on a plain request and on `@ab-testing`; the questions appear; the metric list can be read from the `noibu_create_ab_test` schema; a data-only run finishes and the board renders; Create makes exactly one draft and returns its link; a run without script execution finishes at the viewed level and says so; with Developer mode on a Shopify store, a script reaches the page without being retyped and a cart that already held the same product ends as it started; a schedule is created, and an existing schedule that names the old skill still runs.

What the workspace tests of 9 December 2026 showed (GPT-6.1, desktop app with ChatGPT's browser):

- **The first stage 1 run was not a test of 1.3.0.** The `ab-testing` folder was uploaded alone as a skill beside the installed 1.2.8 plugin. `../querying-noibu-data` did not exist beside it, so ChatGPT copied the 1.2.8 shared scripts into its work folder and edited the renderer until the board rendered, with the old labels. `build_page.py` now stops with an install message when the shared skill is missing or older, and the skill text forbids patching a script or drawing the board by hand. Test a stage only by uploading the whole plugin zip.
- Bundled Python scripts run (Python 3.14.4). **Pillow is not installed.**
- A private Site took one self-contained HTML page of 2.99 MB, and publishing again kept the same URL. The largest size was not tested.
- The browser saves a desktop screenshot as a JPEG a script can open (1348 by 926, the viewport only). **It cannot be set to phone width.**
- A Shopify connector is present with theme tools: list themes and duplicate one through Admin GraphQL, read and write theme files (`theme_bash`, saved with `theme_commit`), screenshot a theme page with pending edits at 1440 or 390 px (`theme_screenshot`), and publish only with explicit confirmation. It was not signed in to a store, so none of this is proven against one.

What a find run on 10 December 2026 showed: a run for add to cart on a store with two existing drafts ended with no tests, and the reply was only the drafts table (with an empty "Why this test" column) and a paragraph of notes. It never said that no new test was found. That ending was copied from Claude ("nothing new but drafts exist: the drafts table alone"). The notes suggest two ideas were dropped because a product page loaded as unavailable and because a collection page had a layout-shift defect; the run's `page.json` was not seen, so that is a reading of the notes. Changed after it: an unread page or a defect on the page never removes a test; fewer than 2 tests triggers a second look through the results already read; a run with no tests sends `no-tests.md`, which says so, lists what was dropped and why, shows the drafts and says what to do next; `build_page.py` refuses a no-test page with an empty `run.killed`.

How stage 2 is put together (design settled with the user on 9 December 2026):

- **Flow:** a Preview test click or "Create a specific A/B test" goes to `references/prototype/README.md`. Everything for one prototype lives in `prototype/<key>/` beside `page.json`. The model writes `test.json`, `context.json`, `state.json`, `capture.json`, `seed.json` and edit files. `plan_slices.py` plans the screenshot crops, `validate_spec.py` owns the design and its versions (`init`, `apply`, `undo`, `restore`, `confirm`), and `build_prototype.py` writes one self-contained `index.html`. A confirm writes `page-update.json`, which is copied into `page.json`.
- **The page carries the test's measured Noibu numbers**, as in Claude. `connected-dashboard.md` states the exception to its rule about report data in Site source.
- **No Pillow.** Each screenshot is embedded once and every block, header, thumbnail and borrowed element is a CSS crop of it (`{crop:<shot>,x,y,w,h}`). `slice.py`, `fidelity_diff.py` and `prune_css.mjs` are not ported. Code-built blocks are compared with the screenshots by eye and marked with `plan_slices.py --code`.
- **Capture levels** match the site read: `scripted` (the capture scripts: `capture.js`, then `shoot_next.js` once per screenshot, then `unshoot.js`), `snapshot` (stills from ordinary browser controls, positions approximate), `none`. `composedFrom` (`code` or `outline`) draws the page from `built/` instead.
- **A browser screenshot is never shown in a phone frame.** A mobile prototype is composed from the store's code, or is a labelled outline. Both scripts refuse the combination. A Shopify app's 390 px screenshot of the unedited live theme can be a reference; the prototype never touches a theme.
- **Publishing:** a private Site, one per prototype, republished to the same link on every edit; a downloadable file when a Site can't be published. The skill never changes a Site's audience.
- **A capture never touches the cart**, unlike the finder's cart read. An element only a filled cart shows is borrowed only if the finder already saved a screenshot of it.
- **A confirmed design** offers Create only. "Build it" is answered with what is and isn't available until stage 3.
- **Shared layer:** the `preview-test` action in `build_presentation.py` and `actions.js` (capability `previewTest`, on by default); optional `prototypeComponent`, `prototypeViewport`, `prototypeUrl` and `design` in schema 3, none of them in the create hash.

Still to test in a ChatGPT workspace for stage 2: a Preview test click reaches the skill and builds a page; the page publishes as a private Site and an edit republishes to the same link; how long a republish takes; whether the browser can open the Site; a typed edit changes the design and a wrong one is refused with a reason; a confirm leads to a board whose Create button carries the confirmed design; a mobile test gives a composed or outline page that says what it is; with Developer mode on, `capture.js` and `shoot_next.js` reach the page unedited and the screenshots line up; with the Shopify app signed in, whether its theme screenshot works on the live theme and gives a file a script can read.

Judgement calls made in stage 2 that the user has not reviewed: the capture never adds to the cart; the share reply mentions that the page includes the test's Noibu numbers; the prototype's first reply is followed by the link on its own line; a board made before a confirm is refused on Create and the rebuilt board is shown.

To build a test zip from uncommitted work, the way `release.yml` does it and without touching the index:

```shell
B=$(mktemp -d) && cp .git/index "$B/index" && GIT_INDEX_FILE="$B/index" git add -A \
  && T=$(GIT_INDEX_FILE="$B/index" git write-tree) && mkdir "$B/build" \
  && git archive --format=tar --prefix=noibu/ "$T" | tar -x -C "$B/build" && rm -rf "$B/build/noibu/.github" \
  && (cd "$B/build" && zip -qr ../noibu-chatgpt.zip noibu -x '*.DS_Store' -x '*__pycache__*' -x '*.zip') && echo "$B/noibu-chatgpt.zip"
```
