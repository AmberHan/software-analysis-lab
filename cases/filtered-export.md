# Which rows get exported?

[简体中文](filtered-export.zh-CN.md) · [Home](../README.md)

**Decision** — Label the action “Export 2 filtered rows”. Keep a separate action for all rows. Leave the implementation open.

This is a fictional worksheet. All the evidence is below. You can review it without a download, an account or an AI model.

## Try it

A user filters a task list to show open tasks and clicks **Export CSV**. A reviewer claims, “The server applies the filter, so exporting all rows is impossible.” Which part can you verify?

| ID | Task | Status |
| --- | --- | --- |
| 11 | Outline | Open |
| 12 | Review | Done |
| 13 | Publish | Open |

- **E01** · The filtered view shows IDs 11 and 13. The button still reads “Export CSV”.
- **E02** · With the filter active, the exported file contains the following rows.

```csv
id,task,status
11,Outline,Open
13,Publish,Open
```

- **E03** · With the filter cleared, a second export contains IDs 11, 12 and 13.
- **E04** · The fictional settings file includes `export_scope = current_view`. There is no trace of where this setting is read.

<details>
<summary>Reveal the evidence log and acceptance test</summary>

| Grade | Claim | Evidence or next check |
| --- | --- | --- |
| A · Confirmed | In the first export, the rows match the filtered view. | E01 + E02. Compare the ID sets. |
| B · Inferred | The current view probably controls the default export scope. | E01–E04 agree. A selected row or a second page could change the result. |
| C · Unverified | A server applies the filter. | Inspect the export handler in an authorized reference implementation. The CSV alone cannot locate the work. |

E03 already shows a way to export every row in this example. One successful comparison says nothing about permissions or pagination.

**Acceptance test for our design** — With 11 and 13 visible, “Export 2 filtered rows” writes exactly those IDs. “Export all 3 rows” also includes 12. With zero matches, disable the filtered action and explain why.

</details>

[Copy the evidence log](../templates/en/evidence-log.md) · [Review a report](../prompts/README.en.md)
