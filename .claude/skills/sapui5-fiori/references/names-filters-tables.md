# sapui5-fiori: names, filter bars and result tables

Read this when a name fails, or before you drive a list report, an analytical list page or a result table.

## Scans, switches and reloads

The `sapui5-fiori` pack ships with the SDK and is experimental (decision 0034). On a Fiori page, `scan()` in `tx run` (no filter: it lists everything, and a long result goes to a
file you grep) lists the page as components first: one line each, with
what it shows and its operations, then the other controls. The first line, `Pack     sapui5-fiori  (<floorplan>; ...)`, names the pack and
the floorplan: it is a sign, not a control.

- In `tx run`, `f = Fiori(tb)` is pre-bound (`f.field("Supplier").set("17300001")`). In a test:
  - Python: `from tricentis_automation.fiori import Fiori; f = Fiori(tb)`
  - C#: `using Tricentis.Automation.Fiori; var f = new Fiori(tb); f.Field("Supplier").Set("17300001");`
  - Java: `import com.tricentis.automation.fiori.*; Fiori f = new Fiori(tb); f.field("Supplier").set("17300001");`
  - JS/TS: `import { fiori } from 'tricentis-automation-sdk'; const f = new fiori.Fiori(tb); f.field("Supplier").set("17300001");`
- A test never scans, and `f.<role>(name)` never needs one first: it resolves live against the page by the name a scan showed.
  Scan once per page to learn the names, then act. A missing, ambiguous, or wrong-role name fails with what was found and the right accessor.
- One launchpad page keeps every app it opened alive, and every step's result, until the document loads again: scans get slower (a
  create page from 12 s to over 30 s) and after many apps or drafts the browser tab can crash. In `tx run`, `reload()` loads the
  document again and keeps the login; do it on a list page, not inside an unsaved draft (after it, Back does not work: open the app by
  URL). A scan that took over 15 s says so. A test that opens many apps can reload between them.
- While components are off, a scan of a Fiori page prints one line naming this pack and the switches (`Pack     sapui5-fiori  (not listed: components are off; run ...)`), and nothing else about the scan changes. `tx skill install` writes this skill whether or not packs are on.
- When packs are enabled, components are listed automatically; only if they are off do `tx experimental on` and `tx packs on` switch them on (`TX_EXPERIMENTAL=on` in a process does the first for that process). `Fiori(tb)` requires `tx experimental on` (or `TX_EXPERIMENTAL=on`) and fails with `ExperimentalOff` while experimental is off; `tb.component(name)` keeps working either way.

## Names
- A field's line may end with `key <Name>` (for example `key PurchasingOrganization`): that name is the same in every session language, so
  prefer it where it is printed: `f.field("PurchasingOrganization")`.
- Fields that share a label are all numbered in page order, `1.Short Text`, `2.Short Text` (or `Group.Label`, `BasicData.Valid To`): use the
  name the scan shows; the plain label then fails and the error lists the same names. A table's column header is not a field.
- Apps built from smart controls (G/L accounts, journal entries) are covered too: any smart filter bar has `f.go()`; a table is named by
  its title (`f.virtual_grid("Line Items")`, `f.growing_table("G/L Accounts")`) and is also `"Results"` (the first result table on the page).
- In a dialog, scope through `f.dialog("Dialog title")`: `f.dialog("Warning").action("Discard Draft").click()`, `f.dialog("Manage Stock").field("Cost Center").set(...)`,
  or `f.growing_table("Dialog title/Table").select(1)` for an untitled dialog item table.
- `f.back()` goes back; `f.page_title()` is the browser title. A radio button or check box is a field you `set("True")`.

## Filter bar (list report and analytical list page)
- `f.field("Supplier").set("17300001")`, `.read()`, `.clear()`; `f.go()` runs the search and the next step waits for the results.
- `set(x)` replaces the value (it removes the tokens already there) and commits it. `read()` returns the typed text, or the tokens joined
  with `|` once a search has turned it into tokens.
- A multi-value filter that takes only the app's own values (Display Journal Entries' Journal Entry) takes `set(x)` as the token the app
  suggests for x; `read()` shows which (`1900000006/1710/0C/2026`): set that full text to pick another. A filter the app keeps disabled
  until another has a value (Company Code there) fails with NotSteerable: set the other one first.
- The app keeps the filters of the last run as the user's variant: start from a state you control. `clear()` also removes the tokens a
  saved variant put in a filter; the scan shows a token as the field's value.
- A filter the page requires says `required` in its scan line: without it `f.go()` fails naming the filter.
- A described value counts when the field then shows more than you typed: `f.field("Display Currency").set("USD")` shows "United States Dollar (USD)".
- Date range filters take a range or a single date as typed: `f.field("Order Date").set("11/01/2026 - 11/30/2026")`. They cannot be emptied (the
  page puts its default back): set a range wide enough for your data, `"01/01/2000 - 12/31/2030"`.
- Type dates in the user's locale format shown by the app (for example `MM/DD/YYYY` vs `DD.MM.YYYY`): a wrong format can leave the field
  in an error state with no message. Read a date already shown on the page to confirm the expected format.
- **Value help** (`value help` in scan):
  `f.field("Supplier").value_help(search="Domestic US*", column="Supplier|Purch. Organization", text="17300001|1710")`
  opens the value help, searches, picks the row whose columns (`column`, joined with `|`) show the texts (`text`), and confirms. A pick that
  fits several rows fails with them (a supplier is listed once per purchasing organization): name more columns.
- **Range upper bound**: `f.field("Document Date").range_to("12/31/2026")`.
- **Adapt Filters**: `f.adapt_filters().add("Created By")` opens Adapt Filters, shows the hidden filter field, and closes the dialog in one call;
  `f.adapt_filters().remove("Created By")` hides it the same way (do not call `.confirm()` after `.add()`/`.remove()`). A field the dialog does not offer fails with the list it does offer.

## Result tables: `growing_table` vs `virtual_grid`
Check the table's scan line:
- `growing list` (`sap.m.Table`) → `table = f.growing_table("Purchase Orders")` (or `f.growing_table("Results")`). Offers `table.load_more()` to load the next page.
- `virtual grid` (`sap.ui.table.Table` / `AnalyticalTable`) → `table = f.virtual_grid("Line Items")`. Has **no `load_more()`** — use `items(first=N)`, `find()`, or `row(where=...)`.
- A row by its cells, the same `where` and `nth` as `Table.row` on any web table: `row = table.row(where={"Purchase Order": po})`.
  A cell matches when its text, or one of its lines, is the text (a purchase order cell shows its type and number on two lines: `po` matches);
  `*` matches any text (`{"Supplier": "*17300001*"}`, several columns must all match); `nth=2` is the second match. Then
  `row.cell("Supplier").read()`, `row.values` (column to text when found), `row.number` (from 1),
  `row.open()`, `row.select()`, `row.deselect()`, and `row.cell("<Column>").click()`, which presses what the cell shows (its
  link or button, else the cell). A grid is searched past its drawn rows and a growing list loads more; a column that is not
  there fails with the columns there are, no match with the rows searched. Prefer `row(where=...)` to `items()` and `find()`.
- Common table methods: `.count()` (total, `0` when empty), `.headers()`, `.items(first=0, limit=50)` (returns `rows`, `first`, `total`, `hint`),
  `.find(text)` (`row`, `cells`), `.open(n)` (1-based; fails if page did not change), `.select(n)` / `.deselect(n)`.
  A table with no rows says `no data` in the scan (`count()` is 0). A table with no selection says `not selectable`.
- A grid draws 9 to 15 rows at a time, a growing list 15 to 20 and more on `load_more()`; a filter that narrows the list is faster than paging.
- A filter that is a Select (such as a status or boolean filter) takes the option's text or key like a choice field.
  Check its value in the scan — some Select filters default to a restrictive option; use `set("<option>")` to broaden it or `clear()` to pick its first option.
- Narrow a search before `f.go()` so the table stays manageable; `scan()` in `tx run` skips table rows on a Fiori page, so read rows with `table.items()` or `table.row(where=...)`.

## Names the scan leaves unnamed, launchpad, overview pages, lists and dialogs
- A button or input the scan lists without a name is named by its short text or its title: `f.action("More").click()`, `f.field("Warehouse No.").set(...)`.
- The basic search box is `f.field("Search").set("text")`. A smart filter field without a name is named by its label (`f.field("Plant")`).
- A launchpad space behind an app is a section: `f.section("Purchasing").open()`.
- An overview page's tile is named by its header: `f.action("Manage Purchase Orders").click()`; a KPI tile's figures are in its scan line.
- A result list's links (document numbers, customers) are listed by text in one `Links` line: `f.action("9400000329").click()`.
- A chart's toolbar buttons are actions: `f.action("Zoom In").click()`, `f.action("Drill Up").click()`, `f.action("Chart Type").click()`.
- A SAP message dialog (`Error`, `Warning`, `Information`) is read via `f.dialog("Error").read()` while open.
- A button with no name, text or title is named by its id (`f.action("Share").click()`, `f.action("Post").click()`, `f.action("Copy")`, `f.action("Create")`, `f.action("Submit")`).
  Such a button is often disabled until a row is selected or the entry is complete.
- List report views and page tabs are sections: `f.section("Predictive Journal Entries").open()`, `f.section("Notes").open()`, `f.section("Recently Used").open()`.
- A form field whose input the scan leaves unnamed is named by its label (`text, by its label`): `f.field("Period").set("11")`, `f.field("Calculate Tax").set("True")`.
- A segmented button's item is an action by its text or tooltip (`f.action("Visual Filter").click()`, `f.action("Chart View").click()`).
- An analytical list page's visual filters (the bar lists above the table) are in the `Chart` line with their values.
