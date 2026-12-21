---
name: tbox-sap-gui
description: 'Covers SAP GUI authoring with tx: connecting, windows, tabs, menus, tables, trees and the status bar. Use when a tx scan names this skill, when driving a SAP transaction, when a click on a SAP tab or table row returns ok but does nothing, or when SAP ids with backslashes like `tabpT\02` fail.'
metadata:
  version: "16"
---

# SAP GUI authoring with tx

SAP GUI runs on Windows, and on macOS for SAP GUI for Java. Syntax: `tx help sap`, `tx help table`.
Scan a SAP window with `tx scan --engine Sap`, or name it: `tx sap window "SAP Easy Access*" scan`.
Read [references/troubleshooting.md](references/troubleshooting.md) for the ok-but-nothing-happened checklist.

## Traps
- `ok` does not prove a SAP action worked. Read the status bar or a value.
- Switch a tab and open a menu item with `input("x")`. `click()` does nothing there.
- Select a table row with `table.row(index=1).select()`. `click()` on a row selects nothing.
- In a CLI table target add `;S:HeaderRow=1`. Without it `$1` is the header row.
- Navigate a tree by path: `tree(id="...").select(["SAP Menu", "Logistics", "Create"])`.
- Steer tree nodes and table rows with `explicit=`, not `Name=`.
- Write ids with a backslash as raw strings: `r"tabpT\02"`.
- Find a field by `name=` when subscreen ids change after Enter.
- Several windows match: the scan lists root refs. Scan one with `tx scan w2`.
- A popup over the main window is a second window. `tx windows` lists them. It is experimental.

## Test systems
- A shared SAP system keeps what every run creates.
- Create the preconditions in the test.
- Never rely on a prefilled number.
- Assert relative to the document the test made.

## Passwords
- Use `--secret-env`. Never type credentials through tx: it keeps the step history.

## SAP Fiori and SAP GUI for HTML
- A control in the nested screen needs `steering={"CrossContextSearch": "True"}`.
- A tile that opens a second tab needs `tb.web.page(title=...)` for that part.
- UI5 row check boxes take `click(simulated=True)`.
- When `tx scan` or `tx run 'scan()'` prints a `Pack` line, install the pack if missing (`tx skill install` afterwards) and read that pack skill.
