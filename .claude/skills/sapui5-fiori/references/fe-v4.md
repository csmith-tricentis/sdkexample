# sapui5-fiori: Fiori Elements V4 (`sap.fe` / `sap.ui.mdc`) apps

Read this when a scan shows `object page (FE V4)` or `list report (FE V4)` (for example Manage Sales Orders V2).

## Create dialogs and choices
- FE V4 Create dialogs use `sap.ui.mdc.Field` inputs (`Create/Sales Order Type`, `Create/Sales Organization`, etc.).
- Set them through `f.dialog("Create").field("Sales Order Type").set("OR")` — the pack commits with `TAB` and waits for OData V4 validation. Click `f.dialog("Create").action("Create").click()`.

## Object page fields (editable vs header mirrors)
- An FE V4 draft object page often shows the same field label twice: once as an editable form input (`1.Sold-to Party`) and once as a read-only header contact (`2.Sold-to Party`).
- `1.<Label>` is always the editable form field; `2.<Label>` is the read-only header mirror.
- Read-only status/header fields (`Overall Status`, `Overall Block Status`, `Incompletion Status`, or by their `key <Name>`) read directly via `f.field("Overall Status").read()`.

## Inline CreationRow tables (`sap.ui.table.Table` inside `sap.ui.mdc.Table`)
- FE V4 item tables (e.g. `Sales Order Items`) are virtual grids with an inline `CreationRow`, resolved directly by their MDC toolbar title (`f.editable_table("Sales Order Items")` / `f.virtual_grid("Sales Order Items")`).
- Add an item through `f.editable_table("Sales Order Items").add_row({"Product": "TG12", "Requested Quantity": "2"})` — pass the key/product column **first** (committing a product suggestion in UI5 resets dependent cells like quantity), then quantity/other columns. The pack commits suggestions, clicks the CreationRow apply button, and waits for the row count to increase.
- To read, find, select, or open rows on the same table, use `row = f.virtual_grid("Sales Order Items").row(where={"Product": "*TG12*"})` (or `f.editable_table(...)`). Call **`row.select()` / `row.open()`** (or pass `row.number`, an `int`, to `tbl.select(row.number)` — never pass the `FioriTableRow` object itself).

## Saving FE V4 drafts (`f.save()`)
- Call `saved_title = f.save()` after filling header fields and items: it clicks the footer `Create`/`Save` button, confirms any `Warnings` dialog (`Save`), waits for OData V4 `draftActivate` (`IsActiveEntity=false` -> `true`) and UI5 settle, and returns the settled `page_title()` (for example `"7587 (Standard Order)"`).
- To test a refused save (negative path), pass `confirm_warnings=False` or check `f.messages()` after `f.save()`.

## List Report FilterFields (`sap.ui.mdc.FilterField`)
- FE V4 filter fields commit values as tokens (for example `f.field("Sales Order").set(order_no)` commits with `ENTER` and verifies the token or value). Then call `f.go()`.
- Remember `f.field("...").clear()` clears existing tokens if a prior run left a filter set.
