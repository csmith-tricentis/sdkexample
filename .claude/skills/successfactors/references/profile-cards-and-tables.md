# People Profile, Cards, Tables, and Read-Only OData

Read this when you read a People Profile, a card or a table, or drive Report Center, Directory or Goals.

## People Profile (`sf.header`, `sf.section`, `sf.card`)
- Latest People Profile renders a Shadow DOM left-rail (`ui5-li`) with category sections (`Personal Data`, `Job Data`, `Compensation`, `Time Management`, `Benefits`, `Performance and Goals`, etc.) and structured `ui5-card` widgets on the right.
- Left-rail `ui5-li` items require piercing the shadow root (`li.shadowRoot.querySelector("li")`); `sf.section(name).open()` handles this and waits until all `CardSkeleton` shimmers disappear.
- Inspect the employee spotlight banner with `hdr = sf.header()` (`hdr.name`, `hdr.title`, `hdr.department`, `hdr.status`, `hdr.text`).
- Inspect cards:
  ```python
  sf.section("Personal Data").open()
  personal = sf.card("Personal Information")
  all_fields = personal.fields()     # dict[str, str]
  nationality = personal.field("Nationality")
  personal.action("Edit")            # opens the card's edit dialog
  ```
- Dashboard cards repeat a title (Goals: one `ui5-card` per goal). `sf.card("test", 2)` is the second one; `.fields()` gives `Days Overdue`, `Progress`, `Status`; `.action("overflow")` presses the icon-only `More actions` button (name, `accessible-name` or `icon` name match). Choosing a menu entry such as `Delete Goal` changes data: do not in tests against a shared tenant.

## Tables (`sf.table`)
- `sf.table(name="Results")` unifies all SuccessFactors table implementations:
  - Scoped UI5 Web Component tables (`ui5-table*`: Directory Search, Pending Workflows)
  - Classic `sap.ui.table.Table` with fixed + scrollable split columns (e.g. Succession Talent Pool nominees)
  - Classic `sap.m.Table` (`sapMListTbl`: Picklist Center, Report Center), including rows with column-0 `<th>` row headers
  - Split header/body `fd-table` grids (e.g. Recruiting `Job Requisitions`), automatically filtering out toolbar layout tables
- Key operations:
  - `tbl = sf.table()` (or `sf.table("Results")`)
  - `tbl.headers() -> list[str]`
  - `tbl.count() -> int`
  - `tbl.rows(first=0, limit=50) -> SuccessFactorsTableRows` (`headers`, `rows`, `total`, `first`)
  - `tbl.find("Jane Smith") -> SuccessFactorsRowMatch` (`row` 1-based, `cells`, `values`)
  - `row = tbl.row({"Current Approver": "Pedro Valdez"}) -> SuccessFactorsTableRow` (`row.cell("Subject")`, `row.click()`)
  - `tbl.row_at(1) -> SuccessFactorsTableRow` (`1`-based) · `tbl.open(1)`: click the row's first link (Directory: opens the profile in a second tab, see `sf.tabs()`)
  - A table that is being re-filtered is awaited (up to 8 s) before a row click fails.

## Report Center, Directory, Goals, and `sf.page_text()`
- `sf.page_text()` walks light DOM and open Shadow Roots, returning clean space-normalized visible text (skipping scripts, styles, and hidden nodes). Use it to assert empty states (e.g. `"No results found"` after Directory search), banners, or section copy without raw DOM/CSS/CrossContextSearch probes.
- Report Center uses classic SAPUI5 `IconTabBar` (`sf.section("All Reports").open()`) and `SegmentedButton` (`sf.action("Reports").click()` / `sf.action("Labels").click()`). Its DynamicPage filter bar can start collapsed — click `sf.action("Expand Header").click()` before `sf.field("Search for reports or labels").set("Pay")`, which automatically triggers search submission.
- Directory `sf.action("Search").click()` automatically settles until result rows or `"No results found"` renders; post-search criteria editing supports `sf.action("Edit Search").click()` (or `sf.action("Update your search criteria").click()`).
- Goals toolbar buttons (`Create Goal`) use `ui5-toolbar-button-xweb-goalmanagementx` where the label lives in the `text` attribute; `sf.action("Create Goal").click()` handles them directly. Clicking `Cancel` on `Create Performance Goal` opens a confirmation dialog (`sf.dialog().action("Discard")` when present).

## Read-Only Same-Origin OData (`sf.data`)
- `sf.data.query(entity, filter=..., fields=..., top=...)` and `sf.data.read(entity, key, fields=...)` call `/odata/v2/<entity>` using the signed-in browser cookies and record every call in the TBox step log.
- Use `sf.data` only for preconditions or ID lookups; always assert user-facing behavior in the UI.
