# sapui5-fiori: create and edit pages, messages, blocking dialogs

Read this when you fill a create or edit page (an object page in edit mode), add rows or save, and when a dialog or a refused save blocks you.

## Create and edit pages (an object page in edit mode)
- A header or form field takes `set()`: `f.field("Supplier").set("17300001")`. It is committed when `set()` leaves the field, so the save sees it.
- A row of an editable table in one call: `row = f.editable_table("Items").add_row({"Material": "TG0011", "Order Quantity": "10", "Plant": "1710"})`
  clicks the table's Create, types each value into its column of the new row in the order given (a material first: the server fills
  the columns that depend on it) and checks it; `f.editable_table("Items").set_row(1, {"Order Quantity": "12"})` changes a row.
  C#, Java, JS: `EditableTable("Items").AddRow(...)`, `editableTable("Items").addRow(...)`. The scan's line for the table lists its columns
  (`columns: Item, Material, ...`), named as `add_row` takes them; an unknown column fails with the columns there are.
  `f.editable_table("Items").items()` returns each row's cells in those columns.
- An item row of a table opens its item page with `f.growing_table("Items (table)").open(1)` (or `f.virtual_grid("Items (table)").open(1)`); `f.action("Apply").click()` returns to the order.
- An item's inline-add table (such as `Pricing Elements`): open the item and its section (`f.section("Pricing").open()`), then call
  `f.editable_table("Pricing Elements").add_row({"Condition Type": "<type>", "Amount": "<amount>", "Currency": "<currency>", ...})`: it clicks
  Create, fills the inline add row (the condition type first), clicks Add and returns the new row once the table shows it.
- One cell is `Section/row.Column`: `f.field("Items/1.Material").read()` (on display as well as edit pages). A section toolbar button is named after the section: `f.action("Items/Create").click()`.
- A section toolbar button that opens a menu (for example `Items/Create` offering item categories): click it, then the menu item by its
  text (`f.action("Items/Create").click(); f.action("Material").click()`). Sub-object item pages have their own fields and `f.action("Apply").click()`.
- **Saving (preferred):** call `saved_title = f.save()` (or `f.save(action="Order")`). It clicks the page footer's Create/Save/Order/Post button, automatically confirms a `Warnings` dialog (`Save`, `Create`, `Continue`, or `OK`) when `confirm_warnings=True` (default), waits for OData V2/V4 draft activation and in-flight `fetch`/XHR requests to settle, and returns the settled `f.page_title()`.
- To handle a save dialog manually instead: `f.action("Create").click()`, then confirm the dialog with the button label it shows (for example `f.dialog("Warnings").action("Save").click()` on FE V4 or `f.dialog("Warnings").action("Create").click()` on FE V2), then call `f.wait_ready()`.
- A choice field (combo box, such as `Purchasing Doc. Type`) shows its text and options in the scan (`choice of 7: Dummy Purchase Order (DB) | ...`).
  `set()` takes an option's text, its key (`ENB`), or its text without the key (`Standard PO` matches `Standard PO (NB)`); an ambiguous or missing text fails with the options.
  When two options share display text, pick by key (`f.field("Plant").set("1710")`); `read()` returns the label with its key (`Plant 1 US (1710)`).
- A field whose scan line says `value help` takes
  `f.field("Supplier").value_help(search="17300001", column="Supplier", text="17300001")` on a create page too: it
  opens the dialog, searches `search`, picks the row whose `column` shows `text`, and waits for the dialog to close. Name more columns with `|` if multiple rows match:
  `f.field("Supplier").value_help(search="17300001", column="Supplier|Purch. Organization", text="17300001|1710")`.
  For freestyle list dialogs without columns, `column` is ignored and `text` matches item lines; `column="*"` matches any column.
- When an app rejects a typed value on a field that requires a value-help pick, `set()` automatically opens the value help and picks the matching entry.
  If still rejected after the pick, `set()` fails with the field's or page's error message.
- A save the app refuses (a missing item, a required field) shows `Message  Messages` in the scan; `f.messages()` returns them joined with `; ` (empty when none).
  A save that shows only warnings stays on the page: click the save button again to confirm, and read `f.page_title()` for the saved number.
- Leaving a create page keeps its draft. `f.back()` on an unsaved draft opens a dialog (`Warning`); pick an option and confirm:
  `f.dialog("Warning").action("Discard Draft").click()`, then `f.dialog("Warning").action("OK").click()`.

## Rows that are forms (Post General Journal Entries)
- Line items are a table of small forms: `f.editable_table("Line Items").set_row(1, {"G/L Account": "31000000", "Debit": "100.00"})` types into row 1's inputs by their labels;
  `add_row({...})` clicks Add and fills the new last row; `.row(where={"G/L Account": "31000000"}).cell("Debit").read()` reads back by column.
  The page starts with two empty rows: fill them with `set_row` first.

## What the app says after a click
- A toast (`1 of 1 journal entries reversed`) disappears in 3 s: `f.toast()` returns the last one shown since the pack's last click (poll it).
- A dialog is read by its title: after Post, `f.dialog("Success").read()` returns the dialog's message text.

## When something blocks
- A dialog in front of the page (an `Existing Draft` dialog with Resume, Discard, Cancel) is named in the failure of whatever you call:
  `a dialog is open and blocks the page: "Existing Draft": ...`. Pick its option: `f.dialog("Existing Draft").action("Discard").click()`. A failed
  `value_help(...)` closes its own dialog first.
- `f.login(url, user, Secret.from_env(...))` handles SAP Logon once and waits for UI5 + the target app to settle without double-loading the Launchpad.
- A launchpad keeps an app with its last route: in a test, `f.open_app("SalesOrder-manageV2", fresh=True)` (or `tb.open(url, fresh=True)`) starts it clean. Wait for a page transition with `f.wait_ready()` or `target.verify(True, prop="Visible", timeout=30000)` (`target.exists()` checks immediately).
