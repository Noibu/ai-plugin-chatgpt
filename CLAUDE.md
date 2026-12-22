# Noibu plugin for ChatGPT

This repository is the plugin package Noibu ships for ChatGPT: ten skills, the Noibu MCP connection and the plugin manifest. The skills are instructions ChatGPT's model reads at run time, so most changes here are prose changes that behave like code changes. `README.md` covers installation, what each skill does and the release process.

The repository is public and this file is tracked in it. Keep customer store names, private links and personal paths out of it.

## How ChatGPT differs from Claude as a host

The skills were ported from Noibu's Claude plugin. The file format is the same (`SKILL.md` with `name` and `description`, plus `references/`, `scripts/`, `assets/`). These are the differences that decide most design questions.

- **No Claude tools exist.** `AskUserQuestion`, `ToolSearch`, `TaskCreate`, `show_widget`, `sendPrompt`, `mcp__…` names and Claude's two browsers mean nothing in ChatGPT. A skill here never names a host tool. It says to discover what the session offers, read that capability's own documentation, and not guess an equivalent.
- **No slash commands.** A skill is invoked with `@skill` in ChatGPT, `$skill` in Codex, or implicitly when the request matches its `description`.
- **Each skill has `agents/openai.yaml`**: display name, short description and the Noibu MCP dependency. Copy one from an existing skill.
- **Only names and descriptions are in context at the start**, inside a budget of about 2% of the context window. Past it, descriptions are shortened or skills are dropped. Keep a description to the workflow and its triggers, near the length of the existing ones (120 to 300 characters).
- **Browser capability varies** by surface, plan and workspace. Clicking and screenshots don't imply that a skill can run JavaScript in a page, change the DOM or CSS, or emulate a phone. Those need to be explicitly supported and approved, and a read-only evaluator stays read-only. Every browser step needs a path that finishes without it.
- **Browser approvals are one per command.** Opening a site and running a script on it are separate prompts, and two prompts open together cancel each other and end the turn. The rules are in `chatgpt-runtime.md` under "Browser".
- **Cards are native inline visualizations** built by `skills/querying-noibu-data/scripts/build_presentation.py`. A button sends a structured `NOIBU_ACTION` request into the conversation. The handler checks it against the original evidence before acting; a click alone authorizes nothing.
- **Skills can link to each other's files** with relative paths (`../querying-noibu-data/references/…`). OpenAI's documentation doesn't mention this; the shipped skills rely on it. It only works when the whole plugin is installed.
- **The model speaks in its own words.** Skills here don't prescribe quiet modes or task lists, and the model never quotes or names a skill file to the user. The one exception is a line a skill marks as fixed wording (a question's text and options, or a sentence to send "as written"), which `querying-noibu-data/SKILL.md` allows.
- **Connecting Noibu is native.** The plugin's Connect flow handles sign-in, and `noibu-setup` is the onboarding skill named in `plugin.json`. A skill carries no connection-check block of its own.
- **Saving and scheduling are ChatGPT's**: Pages, Sites and native scheduled tasks, through the references in `querying-noibu-data`.
- **Bundled Python scripts run in ChatGPT's sandbox**, which had Python 3.14 and no Pillow when checked in December 2026. Scripts use only the standard library. The one exception is `accessibility-audit/scripts/pdf_report.py`, which uses ReportLab when it is installed and stops with a message when it isn't.

OpenAI's documentation gives no size or file-count limits for a skill. Most `SKILL.md` files here are 2,000 to 9,000 characters; `noibu-setup` is the exception at about 26,000.

## How the skills fit together

`querying-noibu-data` is the shared layer. Every other skill links to it and doesn't repeat it.

| File in `skills/querying-noibu-data/` | Holds |
| --- | --- |
| `SKILL.md` | Store resolution, query limits, call metadata (`rationale`, `skill`, `skillStep`, `skillVersion`), how to talk to the user |
| `references/chatgpt-runtime.md` | ChatGPT-specific behaviour: output, files, questions, browser and approvals, scheduling, optional integrations |
| `references/build-report.md` | The steps every full report ends on: write the input, run the builder, show the file, check it, and the fallback |
| `references/presentation.md`, `presentation-contract.md`, `presentation-actions.md` | The board: what each report shows, the input the renderer accepts, how each button's action is handled |
| `references/source-access.md` | The rule that a fix is written only from the merchant's connected and verified source |
| `references/scheduling-delivery.md`, `connected-dashboard.md`, `site-permissions.md` | Scheduled reports and saved Sites |
| `references/console-urls.md` | How a link to the Noibu console is built |

Put a rule about ChatGPT's behaviour or a Noibu tool in that skill, once. A topical `SKILL.md` is a short list of steps, each linking the reference to read at that step.

**The report step is spelled out in each report skill's `SKILL.md`, on purpose.** It is the one exception to "once". Lighter models search a long reference with a filter instead of reading it, and the build step was lost that way: the person got text with button names in bold. `SKILL.md` is always loaded whole, so each report skill has the same short "Finish the report" section naming the script. A new skill that ends in a board needs that section too; `tests/test_report_step.py` fails without it. Keep `build-report.md` short enough to be read in one go.

The skill name is wired into code. `build_presentation.py` keeps a fixed list of workflow names and per-skill schedule wording, and `assets/presentation/actions.js` beside it has its own. Renaming, adding or removing a skill means changing those two files, the table in `README.md`, and any `defaultPrompt` in `plugin.json` that depends on it.

## How `ab-testing` is put together

`ab-testing` is the largest skill and the only one with a pipeline of scripts. It has three parts, each with its own folder under `references/`: the finder (ranked test ideas on a board), the prototype (a working copy of the page with the variation on it) and the build (variation code, a pull request or a Shopify preview theme, QA, the start). The behaviour rules are in the "Rules" section of its `SKILL.md`; change them there, not here.

- **The finder.** The model writes `page.json`. `scripts/build_page.py` validates it and writes `candidates.json` (schema `noibu.ab-candidates/3`), `report.json` and `drafts-table.md`, or `no-tests.md` when the run found no test. `build_presentation.py` renders the board from those. The same `page.json` always gives the same files.
- **The prototype.** Everything for one prototype is in `prototype/<key>/` beside `page.json`. `scripts/prototype/validate_spec.py` owns the design and its versions, and `build_prototype.py` writes one self-contained `index.html`. It is delivered as a file and never published as a Site, because a hosted page asks for a sign-in. With no Pillow, each screenshot is embedded once and every block is a CSS crop of it. A browser screenshot is never shown in a phone frame: a mobile prototype is composed from the store's code or drawn as a labelled outline.
- **The build.** Everything for one build is in `build/<key>/`. It asks what to automate before doing anything, and `scripts/build/make_patch.py` writes the patch.
- **The model never patches a script or writes its output by hand.** A script that can't run stops and prints why. `build_page.py` stops with an install message when `querying-noibu-data` is missing or older, which is what happens when the skill folder is uploaded on its own.
- **`scripts/walkthrough/*.js` are generated** from `src/` by `build.py`. Edit `src/` and rebuild. `src/`, `build.py` and this file are kept out of the release zip by `.gitattributes`.
- **The retired name `ab-test-opportunity-finder` is still accepted**, so that old schedules keep running: as an alias in `build_presentation.py`, as schema `noibu.ab-candidates/2` in `validate_candidates.py` (which `build_presentation.py` imports by its folder path), and in the first lines of the skill.
- **Product, checkout and segment analysis hand a finding to it** through their own `references/ab-test.md`. The finder takes it up in `references/finder/focus.md`.

## Rules for skill text

- Writes need a request. Drafts, tickets, pull requests, theme previews, schedules, sends and test lifecycle changes happen only when the user asks for that action, and a report or recommendation never performs one as a side effect.
- After a write that timed out, read the existing objects before retrying. Duplicate drafts are possible.
- A link to Noibu comes from a tool result or a verified id, following `references/console-urls.md`. No link otherwise.
- Null or missing data is not zero and is not a finding.
- Keep measured fact, correlation and hypothesis apart.
- Never save customer data into the skill folder. Runtime files go in the task's output location.

## Check a change

Run these from the root after changing a skill.

```shell
# Every report skill names the build step, and every report type builds with its buttons: expect "OK"
python3 -B tests/test_report_step.py

# SKILL.md sizes, for comparison with the existing ones
wc -c skills/*/SKILL.md

# Every skill has agents/openai.yaml: expect no output
for d in skills/*/; do [ -f "$d/agents/openai.yaml" ] || echo "$d"; done

# The README table lists every skill folder: expect no output
diff <(grep -o '^| `[a-z-]*`' README.md | tr -d '|` ' | sort) <(ls skills | sort)

# Scripts still parse (this writes no __pycache__, unlike py_compile)
python3 -c "import ast,sys; [ast.parse(open(f).read(), f) for f in sys.argv[1:]]" $(find skills -name '*.py') && echo ok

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

## Test in ChatGPT

Upload the whole plugin zip to a workspace. A skill folder uploaded on its own runs beside whatever plugin version is already installed, and its links to `../querying-noibu-data` point at that older copy or at nothing.

To build a test zip from uncommitted work, the way `release.yml` does it and without touching the index:

```shell
B=$(mktemp -d) && cp .git/index "$B/index" && GIT_INDEX_FILE="$B/index" git add -A \
  && T=$(GIT_INDEX_FILE="$B/index" git write-tree) && mkdir "$B/build" \
  && git archive --format=tar --prefix=noibu/ "$T" | tar -x -C "$B/build" && rm -rf "$B/build/noibu/.github" \
  && (cd "$B/build" && zip -qr ../noibu-chatgpt.zip noibu -x '*.DS_Store' -x '*__pycache__*' -x '*.zip') && echo "$B/noibu-chatgpt.zip"
```

## Release

- A pull request that changes `plugin.json`, `mcp.json`, `assets/` or `skills/` must raise `version` in `plugin.json` above the latest release, or the Version Check workflow fails it.
- A merge to `main` that changes those paths publishes a GitHub release with `noibu-chatgpt.zip`.
- The zip is a `git archive` of `main` with `.github` removed, so every committed file ships unless `.gitattributes` marks it `export-ignore`. A half-ported skill folder on `main` reaches customers.
- There is no `.gitignore`. Don't commit `.DS_Store` or `__pycache__`.
