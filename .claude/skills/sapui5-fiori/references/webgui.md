# sapui5-fiori: SAP GUI for HTML (WebGUI) transactions

Read this when a scan or a task shows SAP GUI for HTML (WebGUI) screens, in the Fiori Launchpad iframe or standalone.

The `sapui5-fiori` pack covers SAP GUI for HTML (Unified Rendering) screens both **inside the Fiori Launchpad iframe** and **standalone** at `/sap/bc/gui/sap/its/webgui?sap-client=100&sap-language=EN&~transaction=<TCODE>`.

## Opening and switching transactions
- Open a standalone transaction directly:
  ```python
  webgui_base = base_url.split("/sap/")[0] + "/sap/bc/gui/sap/its/webgui?sap-client=100&sap-language=EN"
  tb.open(f"{webgui_base}&~transaction=FB50")  # omit fresh=True on WebGUI URLs (browser reload hangs ITS)
  f = Fiori(tb)
  ```
  Or open a Launchpad tile (`tb.open(base_url.split("#")[0] + "#PurchaseRequisition-create", fresh=True)`).
- Switch transactions in-place through the command field:
  ```python
  f.field("Enter transaction code").set("/nME53N")
  ```
  It enters the transaction code with Enter and waits for the new screen to settle.

## Fields, checkboxes, buttons, tabs, popups
- Scan once per screen with `tx run 'scan()'` to see the exact component names (`Pack     sapui5-fiori`). Prefer `Fiori(tb)` over raw `M0:46:...` DOM IDs. **Do not use raw CLI `tx scan` on WebGUI** — it takes 5–15 s and dumps one giant layout `TABLE`; use `tx run 'scan()'`.
- **Fields & checkboxes:** `f.field("Document Date").set("11/24/2026")`, `f.field("Reference").read()`, `f.field("Item OK").set("True")`. Each `set()` commits with Tab and waits for the WebGUI server round trip (`guiAct`).
- **Buttons & Enter:** `f.action("Post").click()`, `f.action("Save").click()`, `f.action("Continue").click()`, `f.action("(F8)").click()`. Use `f.action("Enter").click()` to validate a screen, submit an initial screen (e.g. FB03), or acknowledge a SAP status-bar warning (`Period 12 adjusted...`).
- **Tabs:** `f.section("Quantity").open()`, `f.section("Where").open()`. When a tab and a field share a name (e.g. MIGO's `"Material"`), `f.section("Material").open()` opens the tab and `f.field("Material").set(...)` fills the field automatically.
- **Popups (modal windows):** address fields, actions, and tables inside a popup by `<Popup Title>/<Control>`, e.g.:
  - `f.field("Organizational Levels/Plant").set("1710")`
  - `f.editable_table("Select View(s)/Table").row(where={"View": "Purchasing"}).select()`
  - `f.action("Select View(s)/Continue (Enter)").click()`
- **Status bar (`wnd[0]/sbar_msg`):** read the status bar message with `f.messages()` (returns the status bar text automatically on WebGUI screens, e.g. `"Document 100000012 was posted in company code 1710"` or warning text). If SAP shows a yellow warning that locks edits, call `f.action("Enter").click()` and re-check `f.messages()`.

## SAP table controls (`STCS` item grids)
- Table controls appear in `scan()` by their stripped title (for example `"Items"`, without the changing row count) or `"Table"` / `"Table 2"` (`"Table"` always resolves the screen's main table):
  ```python
  tbl = f.editable_table("Items")  # or f.editable_table("Table")
  tbl.add_row({"Material": "TG12", "Quantity": "5", "Deliv. Date": "12/15/2026", "Plant": "1710", "PGr": "001"})
  rows = tbl.items()  # filled rows only
  row = tbl.row(where={"Material": "TG12"})
  row.select()  # ticks the row selection column (e.g. Select View(s), FB05 open items)
  row.open()  # double-clicks the row (e.g. FB03 line item detail)
  ```
- Remember `tbl.select(n)` / `tbl.open(n)` take a 1-based `int` (`row.number`), or call `row.select()` / `row.open()` directly on the `FioriTableRow`.
- `add_row()` and `set_row()` click each cell to focus it, type textboxes or select dropdowns (such as `D/C`), press Enter on the last textbox, wait for the round trip, and check the status bar if SAP refuses the line.
- Some SAP grids (e.g. FB50 / MIGO) collapse sections or scroll columns off-screen; if a column is not in `tbl.headers()`, scroll or expand the item overview first, or fall back to `tb.web.page()` with `steering={"CrossContextSearch": "True"}` for that specific control.
