# When a step says ok but nothing happened

Read this when a step reports ok and the page did not change.
`ok` means the action was sent, not that the page reacted.

## Checklist
- Verify after acting: `verify` or `read` the value that must have changed.
- Scan the target and read `Enabled` and `Visible`.
- Check for a header row, a disabled or covered control, or a hidden input behind a label.
- Check the page, window or tab. `tx pages` lists the tabs. `tx page --title '...'` picks one.
- Check for a blocking dialog. Answer it with `tx dialog accept` or `tx dialog dismiss`.
- Read the page: a screenshot, the message area, the SAP status bar.

## Workarounds
- A covered or UI5 control: `click(simulated=True)`.
- A control with `pointer-events:none` or inside `fieldset[disabled]` reports ok. Click the covering element or wait for it to go.
- A hidden checkbox or radio button: click its label.
- A web input that ignores the text: `--typing-mode keys`, then `--then ENTER` or `TAB`.
- A SAP tab or menu item: `input "x"`.
- A SAP table target: `;S:HeaderRow=1`.
- After `tx javascript`: `return` a value, so the output shows it.
- After `tx open`: run `tx page` to see where you are.

## Silent ok
- A click on a SAP tab reports ok and does nothing.
- An action on a table header row reports ok and does nothing.
- `check()` on a UI5 row check box reports ok and does nothing.
- A click on a greyed-out button reports ok and does nothing.
