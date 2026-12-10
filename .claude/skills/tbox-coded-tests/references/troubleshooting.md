# When a step says ok but nothing happened, and traps per technology

Read this when a step reports ok and the page did not change, and before you drive SAP GUI, Fiori, Java or a very large screen.

## When a step says ok but nothing happened

`ok` means the action was sent, not that the page reacted. Details and a symptom table: the repo's `docs/guides/troubleshooting.md`.

1. Verify after acting: `verify` or `read` the value that must have changed; do not build on an `ok`.
2. Is the target the one you think? A header row, a disabled or covered control, a hidden input whose label is the visible part. Scan it and read `Enabled` and `Visible`.
3. Is it the right page, window or tab? A second tab needs `tx page --title`; SAP ids change after Enter.
4. A value you set that the page ignores: `typing_mode="keys"` (`--typing-mode keys`, web only), then `--then ENTER` or `TAB`.
5. Read the page: a screenshot, the message area, the SAP status bar.
6. Workarounds: a covered or UI5 control `click(simulated=True)` (a click on a covered, `pointer-events:none` or `fieldset[disabled]` control reports ok: `verify` after the click, and click the covering element or wait for it to go away); a hidden checkbox or radio button, click its label; a SAP tab or menu `input "x"`; a SAP table target `;S:HeaderRow=1`; after `tx js` and `tx open` check the output (`return` a value, `tx page` after an open).
7. A native alert, confirm or prompt blocks the page and the next steps fail: `tx stop`, then open the page again.

## Per technology

Run `tx help <engine>` for the engine you drive (`web`, `sap`, `java`, `dotnet`, `uia`, `winx`) and `tx help table` for tables. The starter guides are in the repo's `docs/guides/`: `web.md`, `fiori.md`, `sap-gui.md`, `java.md`, `windows-desktop.md`. What went wrong most often:

- `ok` does not mean it worked. A click on a SAP tab, an action on a table's header row, `check()` on a UI5 row check box and a click on a greyed-out button all report `ok` and do nothing. Verify the result: read a value or the status bar.
- SAP GUI: switch a tab and open a menu entry with `input "x"` (`element(id=...).input("x")`), not `click`. In a CLI table target add `;S:HeaderRow=1`, or `$1` is the header row. An id with a backslash (`tabpT\02`) is a raw string in Python (`r"..."`). Find a field by `name=` when subscreen ids change after Enter.
- A SAP or other shared test system keeps what every run creates: create the preconditions in the test, never rely on a prefilled number, and assert relative to the document the test made.
- Fiori and SAP GUI for HTML: a control in the nested screen needs `steering={"CrossContextSearch": "True"}`; a tile or link that opens a second tab needs `tb.web.page(title=...)` for that part; UI5 row check boxes take `click(simulated=True)`.
- Java: start with `tb.tasks.call("StartProgram", {...})` without `engine=`, take the window by `business_params={"Caption": "<title>"}`, and find controls by `name=` or `params={"Text": ...}`. A `tx scan` of a Swing program with a JTree fails: read the names from the program.
- A `tx scan` of a very large screen can take over a minute: run it with a timeout and a filter.
