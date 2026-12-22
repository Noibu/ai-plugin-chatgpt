# Build and show the interactive report

Read this whole file before the last step of a full report. Every step is required: a skipped one leaves the person with plain text and nothing to click.

- **A full report** is any request that isn't one narrow question, such as "run a tech diagnosis", "how is my store doing" or "what is broken". When unsure, build the report.
- **Not a full report:** a follow-up on one finding (Investigate, Get fix, a "why" question) and a scheduled delivery. They follow their own steps.

## 1. Write `report.json`

Save the measured results in the task's output folder, in this shape:

```json
{
  "schema": "noibu.presentation/1",
  "reportId": "<lowercase-letters-digits-hyphens>",
  "workflow": "<this skill's name>",
  "domain": {"name": "<store domain>", "id": "<resolved UUID>"},
  "window": {"start": "<ISO time with timezone>", "end": "<ISO time with timezone>", "label": "<dates as shown>"},
  "generatedAt": "<ISO time with timezone>",
  "summary": "<one or two measured conclusions>",
  "kpis": [{"label": "<metric>", "value": "<formatted value>", "detail": "<denominator>"}],
  "funnel": [{"label": "<stage>", "count": null}],
  "tables": [{"title": "<title>", "columns": ["<label>", "<number>"], "rows": [["<row>", null]]}],
  "findings": [
    {"id": "<finding-1>", "title": "<title>", "evidence": "<measured evidence>", "category": "merchant"},
    {"id": "<finding-2>", "title": "<title>", "evidence": "<measured evidence>", "category": "performance",
     "performance": {"metric": "CLS", "value": null, "unit": "score", "percentile": "p75"}},
    {"id": "<finding-3>", "title": "<title>", "evidence": "<measured evidence>", "category": "vendor"}
  ],
  "caveats": ["<coverage limit>"]
}
```

- **Values:** replace every `<…>` and leave out the fields you have no data for. `null` means not measured. Never make up a value.
- **`category`** decides the buttons. Set it on every technical finding: `merchant`, `performance`, `vendor` or `accessibility`. Leave it out on a marketing or UX finding.
- **Units:** `ms` for LCP and INP, `score` for CLS.
- **What each report shows:** "Default report compositions" in [the report design](presentation.md).
- **Every other field:** [the input contract](presentation-contract.md).

## 2. Run the builder

```text
python3 <plugin>/skills/querying-noibu-data/scripts/build_presentation.py <task-output>/report.json --output <task-visualization>/noibu-report.html
```

- Use `python` or `py -3` where `python3` isn't found.
- If it prints `Invalid presentation: …`, correct that field and run it again. An error is never a reason to answer in text.
- Never write the report's HTML by hand while the builder can run.

## 3. Show it in the reply

- Load the available visualization skill, then show the file inline through this session's own visualization mechanism, not as an HTML code block.
- Where the session supports the visualization content reference, put `visualize{"path":"<actual absolute generated path>"}` in the final response.
- A file that isn't shown in the reply has not been delivered.

## 4. Check before sending

- The builder ran in this turn, and the reply shows the file it made.
- The buttons the builder listed match the findings:

| Finding | Buttons |
| --- | --- |
| Merchant or performance, in a technical diagnosis | **Investigate**, **Get fix**, **Open a Ticket** |
| Merchant or performance, in another report | **Investigate**, **Open a Ticket**; performance also has **Get fix** |
| Vendor | **Prepare vendor message** |
| Any other | **Investigate** |
| An accessibility audit's findings, together | **Auto-draft PR**, **Auto-create tickets** |

- No button's name is typed in the reply as if it could be clicked.

If one of these isn't true, go back to that step instead of sending.

## When it can't be shown

Only after a step was tried and failed, or when the session has no such tool. Use the first that works:

1. **The builder can't run, but the session can show a visualization:** fill in [the board template](../assets/presentation/board.html) with [its controller](../assets/presentation/actions.js), under the rules in [the report design](presentation.md#build-and-render).
2. **The report is built but can't be shown inline:** run the builder again with `--standalone` into the task's output folder. Give the person that file and a short summary. Its buttons give them a request to copy into the chat.
3. **Neither:** give the report as text and tables, then one numbered line per finding with what to type next, such as "Type: investigate finding 2". Don't format those lines as buttons.

Each time, say in one line that the interactive report couldn't be shown here and what they got instead.
