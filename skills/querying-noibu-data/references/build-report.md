# Build and show the interactive report

Read this whole file before the last step of a full report. It is short on purpose. Don't search it for keywords or read a part of it: every step below is required, and a skipped one leaves the person with plain text and nothing to click.

A full report is any request that isn't one narrow question. "Run a tech diagnosis", "how is my store doing" and "what is broken" are full reports. When unsure, build the report. A follow-up on one finding (Investigate, Get fix, a "why" question) and a scheduled delivery are not: they follow their own steps.

## 1. Write `report.json`

Save the measured results in the task's output folder, in this shape. Replace every `<…>`, leave out the fields you have no data for, and never make up a value. `null` means not measured.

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

- `category` decides the buttons, so set it on every technical finding: `merchant`, `performance`, `vendor` or `accessibility`. Leave it out on an ordinary marketing or UX finding.
- LCP and INP use `"unit": "ms"`; CLS uses `"unit": "score"`.
- Each workflow's own contents are under "Default report compositions" in [the report design](presentation.md). Every other field is in [the input contract](presentation-contract.md).

## 2. Run the builder

```text
python3 <plugin>/skills/querying-noibu-data/scripts/build_presentation.py <task-output>/report.json --output <task-visualization>/noibu-report.html
```

Use `python` or `py -3` where `python3` isn't found. The builder uses only the standard library. Never write the report's HTML by hand while the builder can run.

If it prints `Invalid presentation: …`, correct that field in `report.json` and run it again. An error here is never a reason to answer in text.

## 3. Show it in the reply

Put the file the builder made inline in the reply, through this session's own visualization mechanism, not as an HTML code block. Load the available visualization skill first. Where the session supports the visualization content reference, that is `visualize{"path":"<actual absolute generated path>"}` in the final response. A file that isn't shown in the reply has not been delivered.

## 4. Check before sending

- The builder ran in this turn, and the reply shows the file it made.
- The builder's last lines list the report's buttons. A technical finding has **Investigate**, **Get fix** and **Open a Ticket**; a vendor finding has **Prepare vendor message**; every other finding has **Investigate**.
- No button's name is typed in the reply, in bold or otherwise, as if it could be clicked.

If one of these isn't true, go back to that step instead of sending.

## When it can't be shown

Only after a step above was tried and failed, or this session has no such tool. Take the first that works:

1. **The builder can't run, but the session can show a visualization.** Fill in [the board template](../assets/presentation/board.html) with [its controller](../assets/presentation/actions.js), under the rules in [the report design](presentation.md#build-and-render).
2. **The report was built but can't be shown inline.** Run the builder again with `--standalone`, writing to the task's output folder, and give the person that file with a short summary. Its buttons give them a request to copy into the chat.
3. **Neither.** Give the report as text and tables. End with one numbered line per finding saying what they can type to go further, such as "Type: investigate finding 2". Those are things to type, so don't format them as buttons.

In all three, say in one line that the interactive report couldn't be shown here, and which of these they got. Never say it was shown when it wasn't.
