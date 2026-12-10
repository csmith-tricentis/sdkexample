# sapui5-fiori: object pages, charts and T-accounts

Read this before you read a display page: sections, header fields, charts, an analytical list page's View By, a T-account view.

## Object page
- A section is accessed with `f.section("Items")`: `.open()` opens its tab; then `.count()`, `.headers()`, `.items()`, and `.read()`.
- A header or body field is read by its label: `f.field("Target Value").read()`. It reads as the page shows it, with its unit (`"1 PC"`, `"30.00 USD"`), and `''` when the page shows `–`.
  A header field whose label shows no text is named by its property in the scan (`f.field("Supplier")` on a purchase order item).
- A segmented button (`Table View | Chart View`) is an action: `f.action("Chart View").click()`. The chart is then accessed with
  `f.chart("Chart").read()` (or by its title), summarizing what it draws (`<type>; <N> data points; by <dimensions>; measures <measures>`).
  Check the chart type, dimensions or measures in it.
- A T-account view (the journal entry's Accounting Impact, after `f.go()`) is a table by its title:
  `f.virtual_grid("Accounting Impact").row(where={"G/L Account": "21100000"}).values["Debit/Credit"]`
  and `["Amount"]` (`"Credit"`, `"1,000.00 USD"`, as shown); columns Group, G/L Account, G/L Account Name, Debit/Credit, Amount, Journal Entry, Posting Date, and
  `where` also takes any fact of an item by its label (Profit Center).
- An analytical list page's chart has `View By` as a field: `f.field("View By").set("Material")` opens its list of dimensions, picks one and waits
  until the chart's breadcrumbs show it; `f.field("View By").read()` is the dimension shown now (`Plant`). A dimension the list does not have fails
  with the ones it has.
- `f.back()` returns to the list; its filters are as you left them.
