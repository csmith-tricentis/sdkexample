---
name: sapui5-fiori
description: Use when a scan shows `Pack     sapui5-fiori`, or the app is an SAP Fiori launchpad, UI5 app, or SAP GUI for HTML (WebGUI) transaction, or a SAP test needs data it should not build in the UI. Read together with the tbox-coded-tests skill.
---
# SAP Fiori and UI5 pages with the typed `Fiori` SDK

The `sapui5-fiori` pack ships with the SDK as an experimental submodule (decision 0034). Details live in `references/` next to this file
(`tx skill install` writes them): read the reference a page needs when you hit it.

## Setup, scan, and typed handles
- When packs are enabled, `scan()` lists components automatically (if it prints `not listed: components are off`, run `tx experimental on` and `tx packs on`).
- `tx run 'scan()'` lists components first with explicit state (`virtual grid` vs `growing list`, `selectable`, `required`, `no data`, `columns`),
  then the other controls. The `Pack     sapui5-fiori` line is a sign, not a control. A test never scans: scan once per page (`f.field(...)` resolves live).
- In `tx run`, `f = Fiori(tb)` is pre-bound. In a test:
  - Python: `from tricentis_automation.fiori import Fiori; f = Fiori(tb)`
  - C#: `using Tricentis.Automation.Fiori; var f = new Fiori(tb);`
  - Java: `import com.tricentis.automation.fiori.*; Fiori f = new Fiori(tb);`
  - JS/TS: `import { fiori } from 'tricentis-automation-sdk'; const f = new fiori.Fiori(tb);`
- Pick the typed accessor matching the control's kind (wrong kind fails naming the right accessor):
  - `f.field(name)`: `.read()`, `.set(v)`, `.clear()`, `.value_help(column=..., text=..., search=...)`, `.range_to(v)`
  - `f.adapt_filters()`: `.add(field)`, `.remove(field)` (each opens, toggles, and closes the dialog — no `.confirm()` needed)
  - `f.action(name)`: `.click()` — plus shorthands `f.go()`, `f.back()`, `f.messages()`, `f.toast()`, `f.page_title()`
  - `f.growing_table(name)`: `.count()`, `.headers()`, `.items()`, `.find(text)`, `.row(where=...)`, `.open(row)`, `.select(row)`, `.deselect(row)`, `.load_more()`
  - `f.virtual_grid(name)`: same table calls, **no `load_more()`** — use `items(first=N)`, `find()`, or `row(where=...)`
  - `f.editable_table(name)`: `.add_row({...})`, `.set_row(row, {...})`, `.items()`, `.row(where=...)`
  - `f.section(name)`: `.open()`, `.read()`, `.items()`, `.count()`, `.headers()`, `.add_row({...})`, `.set_row(row, {...})`
  - `f.chart(name)`: `.read()` · `f.dialog(title)`: `.read()`, `.action(name).click()`, `.field(name)`

## Look for these in the scan and SAP-wide gotchas
- `key <Name>` on a field's scan line: language-independent name across SAP sessions (`f.field("PurchasingOrganization")`).
- Numbered names (`1.Short Text`, `Group.Label`): use as shown. Dialog controls use `f.dialog("Warning").action("Discard Draft").click()`.
- `required`, `value help`, `choice of N: ...`, `columns: ...`: what `set()`, `value_help()`, and `add_row()` expect. `f.go()` names any blocking filter.
- **Variants and tokens:** filter bars keep the user's last variant between runs — explicitly `set()` or `clear()` filters you depend on.
  On `MultiInput` filters, `set(x)` replaces existing tokens and commits validated suggestions; `clear()` removes tokens.
- **Launchpad memory and sign-in:** the launchpad keeps opened apps alive until reload (slow scans warn at >15 s); use
  `tb.open(url, fresh=True)` or `reload()` (on a list page, not inside an unsaved draft). `tb.open(url)` waits for UI5 to settle and fails at once on SAP Logon.
- **Drafts and messages:** leaving a create/edit page leaves a draft alive (`f.dialog("Warning").action("Discard Draft").click()`).
  After a refused save, `f.messages()` returns UI5 messages or the WebGUI status bar; `f.toast()` returns the last toast.
- **SAP GUI for HTML (WebGUI):** both Launchpad WebGUI tiles and standalone `/sap/bc/gui/sap/its/webgui?...&~transaction=<TCODE>` screens are claimed by this pack (`f.field()`, `f.action()`, `f.section()`, `f.editable_table()`, `f.messages()`, `f.field("Enter transaction code").set("/nME53N")`). Read `references/webgui.md`.

## The calls you need most
- Filter bar: `f.field("Supplier").set("17300001")`, `f.go()`, `f.field("Supplier").value_help(search="Domestic US*", column="Supplier|Purch. Organization", text="17300001|1710")`.
- Result table: `row = f.growing_table("Purchase Orders").row(where={"Purchase Order": po})`, then `row.cell("Supplier").read()`, `row.open()`, `row.select()` (note: `tbl.open(n)` / `tbl.select(n)` take `int` `row.number`, not the `FioriTableRow` object).
- **Scan-discovered guides:** when a scan's `Pack` line names a reference under `sapui5-fiori/references/` (e.g. `fe-v4.md`, `webgui.md`, `app-post-gl.md`), read that reference for that page's floorplan/app patterns.
- Create page: `f.field("Supplier").set(...)`, `f.editable_table("Items").add_row({"Material": "TG0011", "Order Quantity": "10", "Plant": "1710"})`, `f.action("Order").click()`, `f.page_title()`.
- Object page: `f.section("Items").open()`, `f.field("Target Value").read()`.

## Typed SAP APIs for test data (`f.data`)
Use released SAP OData APIs through `f.data` for setup, preconditions, and lookups when building data in the UI is not what the test checks;
**the step the test asserts always runs in the UI.** Calls use the signed-in browser session (no passwords, automatic CSRF on writes) and log steps:

```python
from tricentis_automation.fiori import Fiori
f = Fiori(tb)
f.data.apis()                                                              # -> SapApiCatalog (v2, v4)
stock = f.data.api("API_MATERIAL_STOCK_SRV").entity("A_MatlStkInAcctMod")
stock.fields()                                                             # property names from $metadata
stock.list(filter="Material eq 'TG0011' and Plant eq '1710'", top=5)       # SapEntityRecord[] (.fields + .raw_json)
po = f.data.api("API_PURCHASEORDER_PROCESS_SRV").entity("A_PurchaseOrder").get("'4500000001'")
```

Read `references/data-apis.md` for `f.data` (`api().entity()` list/get/create/update, `request()`, and V2/V4 notes).

## References (next to this file)

| Read | When |
| --- | --- |
| `references/names-filters-tables.md` | a name fails; filter bars, dates, value help, Adapt Filters; growing tables vs virtual grids |
| `references/create-and-edit.md` | create/edit pages, `editable_table`, item rows, choices, saving, drafts, toasts, blocking dialogs |
| `references/object-page.md` | display pages: sections, header fields, charts, View By, T-account views |
| `references/webgui.md` | SAP GUI for HTML (WebGUI) transactions: `FB50`, `MIGO`, `ME21N`, `VA01`, status bar, STCS tables, popups |
| `references/fe-v4.md` | Fiori Elements V4 (`sap.fe` / `sap.ui.mdc`) apps: `CreationRow`, `FilterField` tokens, `ODataV4Selection` |
| `references/app-post-gl.md` | Post General Journal Entries (`#AccountingDocument-postGLDocument`) app-specific patterns |
| `references/data-apis.md` | SAP test data over `f.data`: generic OData client (`apis`, `check`, `api().entity()`, `request`), V2/V4 notes |
