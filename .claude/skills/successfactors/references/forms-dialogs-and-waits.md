# Forms, Dialogs, Dates, and Settle Signals

Read this when you fill a field or a date, answer a dialog, or wait for a SuccessFactors page to settle.

## Fields (`sf.field`) and Dates (`sf.date`)
- `sf.field(name)` works seamlessly across:
  - UI5 Web Components: `ui5-input*`, `ui5-textarea*`, `ui5-select*`, `ui5-combobox*`, `ui5-switch*`, `ui5-checkbox*`
  - Classic SAPUI5: `sap.m.Input`, `sap.m.ComboBox`, `sap.m.Select`, `sap.m.SearchField`, `sap.m.CheckBox`, `sap.m.Switch`, `sap.m.TextArea`
  - Native JUIC MDF comboboxes on both Manage Data and Manage Positions: fixed-option (`noTypeAhead: true`, e.g. Manage Positions object type, `Include Inactive Records`, `Create New`, `To Be Hired`) open via their toggle control (`sf.field(...).options()` enumerates choices), while type-ahead comboboxes (`Select a record to display`, `Job Code`, `Cost Center`) clear stale popups, search by trailing `(code)` first with display-name fallback, pick from the owned listbox, and wait for dependent controls to enable
  - Native HTML inputs inside custom widgets
- Combo boxes and selects accept visible option text (`sf.field("Time Type").set("Sickness")`) and raise a clear error listing valid choices if a choice does not exist. Inspect choices with `sf.field("Time Type").options()`.
- Search fields (`sap.m.SearchField`, `<input type="search">`, and search-placeholder inputs) automatically trigger search submission (`fireSearch` / Enter) when `.set(query)` is called.
- Fields that are not text inputs: rows of a multi-select `ui5-list` (`Home Page Settings` > `Quick Links`/`Quick Actions`), visually hidden checkboxes (Directory facets, Team Absence Calendar `Absent (0)`), and ARIA checkboxes. They read `"true"` / `"false"` and toggle with `.set()`. `sf.fields()` (or `sf.dialog().fields()`) lists every name the page accepts.
- A `ui5-select` or `ui5-combobox` without a label takes the nearest heading as its name (`Documents` on the profile Documents section), else `Dropdown`, `Dropdown 2`. Its `.options()` and `.set()` use the `ui5-option` texts.
- Switches and checkboxes return lowercase `"true"` / `"false"` from `.read()` and accept `"true"` / `"false"` (or `"yes"` / `"no"`) in `.set()`.
- `sf.date(name).set("Dec 15, 2026")` handles both `ui5-date-picker*` and classic `sap.m.DatePicker`, firing change events and settling so calculated fields (such as `Requesting` days and `Returning to Work On`) recompute cleanly.

## Dialogs (`sf.dialog`)
- SuccessFactors mixes classic SAPUI5 modals (`.sapMDialog`, e.g. `Request Time Off`, `Edit Personal Information`) and UI5 Web Component dialogs (`ui5-dialog*`, e.g. `Home Page Settings`).
- Always scope controls inside an open modal via `sf.dialog()`:
  ```python
  dlg = sf.dialog("Request Time Off")
  dlg.field("Time Type").set("Sickness")
  dlg.date("Start Date").set("Dec 15, 2026")
  dlg.date("End Date").set("Dec 16, 2026")
  sf.wait_ready()
  dlg.dismiss()  # clicks Cancel/Close safely
  ```
- `sf.dialog().wait_open()` waits for OData field hydration (such as `Time Type` and `Available Balance` on `Request Time Off`) before returning.
- Classic SAPUI5 ComboBox selections inside dialogs automatically verify that async OData hydration did not snap the selection back to its prior default.
- `dlg.fields()` / `dlg.actions()` list what the dialog holds; `sf.action(name)` also clicks menu entries and tabs (`dlg.action("Quick Links")`).
- Using `tb.component("<DialogTitle>/<ControlName>")` also scopes into the active dialog.

## Settle Signals (`sf.wait_ready`)
- `sf.wait_ready()` uses a single-tick fast path (returns immediately when idle) and polls only when any of the following are active:
  1. Classic SAPUI5 busy indicators, dirty core, `_autoWaiter`, or `BusyIndicator` overlays (shared with `sapui5-fiori`).
  2. Active non-telemetry XHR/fetch requests (bounded at 5 s per request so background pollers never stall settling).
  3. UI5 Web Component `ui5-busy-indicator*[active]` (including scoped `ui5-busy-indicator-xweb-*`).
  4. People Profile / Horizon skeleton shimmer placeholders (`[data-testid="CardSkeleton"]`, `[class*="Skeleton_shimmer"]`).
  5. Visible `[aria-busy="true"]` regions.
- Several tabs: when a click opens a second tab and none is picked, calls follow the newest one; a picked tab whose title changed is released. `sf.tabs()`, `sf.switch_tab(title)` and `sf.close_tab()` control it.
- Transient SPA/MDF route transition errors (`No matching tab was found`, `Execution context was destroyed`) are retried automatically during settling and bundle calls.
