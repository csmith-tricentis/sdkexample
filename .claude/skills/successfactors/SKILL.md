---
name: successfactors
description: "Use when `tx run 'scan()'` shows `Pack     successfactors`, or the app is an SAP SuccessFactors tenant (`*.hr.cloud.sap`, `*.successfactors.com`, `*.sapsf.com`), Latest Home, People Profile, Org Chart, Directory, Time Off, Workflows, or Goals. Read together with the tbox-coded-tests skill."
metadata:
  version: "18"
---
# SAP SuccessFactors pages with the typed `SuccessFactors` SDK

Install the standalone `successfactors` pack with `pip install tricentis-automation-pack-successfactors` and refresh agent skills with `tx skill install`. No experimental flag is required. It drives both UI5 Web Components (`ui5-*` / scoped `ui5-*-xweb-*` Shadow DOM) and classic SAPUI5 (`sap.m.*` / `sap.ui.table.*`) on SuccessFactors tenants. Detailed guides live in `references/` next to this file.

## Setup & exact API signatures (`sf = SuccessFactors(tb)`)
- Toggle packs per session without mutating `TX_PACKS` via `tb.use_packs("off"|"on"|"successfactors")`, or pass `tb.scan(raw=True)` (`tx run 'scan(raw=True)'`) for a one-off raw TBox scan.
- Imports:
  - Python: `from tricentis_automation.successfactors import SuccessFactors; sf = SuccessFactors(tb)`
  - C#: `using Tricentis.Automation.SuccessFactors; var sf = new SuccessFactors(tb);`
  - Java: `import com.tricentis.automation.successfactors.*; SuccessFactors sf = new SuccessFactors(tb);`
  - JS/TS: `import { SuccessFactors } from 'tricentis-automation-pack-successfactors'; const sf = new SuccessFactors(tb);`
- Exact Python signatures and return types (`tb.web.page().url()` is a **method**, not a property):
  - `sf.login(username: str, password: Secret, timeout: int = 45000) -> None` (no-op if signed in; use `os.environ["SUCCESSFACTORS_USER"]` and `Secret.from_env("SUCCESSFACTORS_PASSWORD")`)
  - `sf.wait_ready(timeout: int = 30000) -> None` · `sf.home() -> None` (Latest Home URL is `/sf/start` or `/sf/intent/Homepage-display`; after a hand-off to another host, such as Learning, it returns to the last SuccessFactors address)
  - `sf.navigate(menu_path: str) -> str`: Horizon Side Nav, single module or `"Parent > Child"` (e.g. `"My Employee File"`, `"Org Chart"`, `"Directory"`, `"Goals"`, `"Reporting"`, `"Recruiting > Job Requisitions"`, `"Succession > Talent Pools"`)
  - `sf.search(query: str, target: str | None = None) -> str` · `sf.search_box` (`.read() -> str`, `.set(q)`, `.clear()`, `.launch(q, target=None) -> str`, `.suggestions(q=None) -> list[str]`)
  - `sf.quick_action(name: str) -> None`: Latest Home Quick Actions / Quick Links (`"Request Time Off"`, `"Pending Workflows"`, `"View Settings"` — falls back to Home Page Settings gear if banner dismissed)
  - `sf.header() -> SuccessFactorsHeaderInfo`: `.name`, `.title`, `.department`, `.status`, `.text` (all `str`)
  - `sf.sections() -> list[str]` · `sf.section(name: str)` (`.open() -> None`, `.read() -> str`): People Profile left-rail, Horizon tabs, classic `IconTabBar`
  - `sf.cards() -> list[str]` · `sf.card(title: str, nth: int = 1)` (`.title`, `.read() -> str`, `.fields() -> dict[str, str]`, `.field(label: str) -> str`, `.action(action_name: str) -> None`; the action matches a button label, `accessible-name`, or `icon` name such as `"overflow"`; `.fields()` of a goal card gives `Days Overdue`, `Progress`, `Status`)
  - `sf.field(name: str)` (`.read() -> str`, `.set(value: str) -> None`, `.clear() -> None`, `.options() -> list[str]`): UI5 WC, classic SAPUI5, MDF autocomplete comboboxes, search fields (submits search), switches/checkboxes (`.read()` returns lowercase `"true"` / `"false"`)
  - `sf.fields() -> list[str]` · `sf.actions() -> list[str]` · `sf.dialog().fields()` · `sf.dialog().actions()`: the names `field(name)` / `action(name)` accept on the page, or in the open dialog (list rows that select, hidden checkboxes, and unlabeled dropdowns appear as fields)
  - `sf.tabs() -> list[str]` · `sf.switch_tab(title: str) -> None` · `sf.close_tab() -> None`: a Directory row or a link can open a second tab; calls follow the newest tab until you switch back
  - `sf.date(name: str)` (`.name`, `.read() -> str`, `.set(value: str) -> None`, `.clear() -> None`)
  - `sf.table(name: str = "Results")`: `.headers() -> list[str]`, `.count() -> int`, `.rows(first=0, limit=50) -> SuccessFactorsTableRows` (`.first`, `.total`, `.headers`, `.rows: list[list[str]]`), `.find(text: str) -> SuccessFactorsRowMatch` (`.row: int` 1-based, `.cells: list[str]`, `.values: dict[str, str]`), `.row(where: dict[str, str], nth=1) -> SuccessFactorsTableRow` (`.index: int`, `.values: dict[str, str]`, `.cell(col) -> str`, `.click(col=None) -> None`), `.row_at(row_number: int) -> SuccessFactorsTableRow`, `.open(row_number=1) -> None`
  - `sf.dialog(title: str | None = None)`: `.exists() -> bool`, `.wait_open(timeout=20000) -> SuccessFactorsDialog`, `.title() -> str`, `.read() -> str`, `.field(name)`, `.date(name)`, `.fields() -> list[str]`, `.actions() -> list[str]`, `.action(name) -> None`, `.dismiss() -> None`
  - `sf.action(name: str).click() -> None` (buttons, links, toolbar buttons, `"Reports"`/`"Labels"`, `"Edit Search"`, `"Expand Header"`)
  - `sf.page_text() -> str`: space-normalized visible text across light DOM + open Shadow Roots (use for empty states, banners, and section text instead of raw DOM/CSS/CrossContextSearch)
  - `sf.org_chart() -> list[SuccessFactorsOrgNode]` (`.name`, `.title`, `.detail`) · `sf.messages() -> list[str]`
  - `sf.data.query(entity: str, *, filter=None, fields=None, top=None) -> str` · `sf.data.read(entity: str, key: str, fields=None) -> str`

## Key SuccessFactors behaviors
- **Shadow DOM piercing:** Prefer `sf.*` handles and `sf.page_text()` over raw CSS/XPath/JS or `CrossContextSearch`.
- **Report Center & Goals:** Report Center's filter bar may start collapsed — call `sf.action("Expand Header").click()` before `sf.field("Search for reports or labels").set(...)`. On Goals, clicking `Cancel` on `Create Performance Goal` opens a `Discard` confirmation dialog (`sf.dialog().action("Discard")`).
- **Classic modals & settling:** Scope modal controls through `sf.dialog()` and dismiss with `sf.dialog().dismiss()`. `sf.navigate()`, `sf.section().open()`, `sf.dialog().wait_open()`, and Directory `Search` settle async hydration automatically.
- **Dynamic tenant counts & Team Absence Calendar:** Never assert exact tenant-wide ratios (e.g. `"20 / 21"`). On Team Absence Calendar, `Legend` and `Today` are button actions (verify via `sf.action("Legend")` / `sf.action("Today")`, not `sf.page_text()` alone), the search input is `"Search for a user to see their absences in the calendar."`, and `sf.table().count() >= 10` checks visible rows.
- **Plain controls:** `sf.action(name)` also clicks menu entries (User Menu `About`, `Sign Out`), list rows (People Selector) and dialog tabs (`Home Page Settings` > `Quick Links`); buttons win a name clash. Toggle rows of a multi-select list with `sf.dialog().field("Time Sheet").set("true")`; Directory facet checkboxes (`"Boston (10000-0001) 2"`, matched by prefix) work the same. An unlabeled dropdown is named after its nearest heading (Documents filter: `sf.fields()[0]`), else `Dropdown N`.
- **Second tabs:** `sf.table().open(1)` and `row.click()` on a Directory result open the profile in a new tab; the pack follows it. `sf.switch_tab("Employee Search*")` goes back, `sf.close_tab()` closes the current one.
- **Fast authoring:** Read references lazily; batch 4–6 exploration steps in one Python script against `TBox.session(shared=True)` (skip 1-step `tx` CLI loops). Use `with tb.group("..."):` natively in Python and load `.env` files with pure stdlib (never `import dotenv`).

## Common pattern (test + stdlib conftest)
```python
import os
from tricentis_automation import Secret, TBox
from tricentis_automation.successfactors import SuccessFactors

# In conftest.py: load .env with stdlib before TBox.session(shared=...), close in finally unless TBOX_SHARED=1
sf = SuccessFactors(tb)
with tb.group("Sign in and open My Employee File"):
    sf.login(os.environ["SUCCESSFACTORS_USER"], Secret.from_env("SUCCESSFACTORS_PASSWORD"))
    assert "/sf/start" in tb.web.page().url() or "Homepage-display" in tb.web.page().url()
    sf.navigate("My Employee File")
    sf.section("Job Data").open()
    supervisor = sf.card("Job Information").field("Supervisor")
```

## References (next to this file)

| Read | When |
| --- | --- |
| `references/shell-and-navigation.md` | Login, Side Nav (`Parent > Child`), Global Search, Latest Home Quick Actions, Org Chart |
| `references/profile-cards-and-tables.md` | People Profile header/cards, `sf.page_text()`, tables, Report Center, Goals, `sf.data` |
| `references/forms-dialogs-and-waits.md` | MDF comboboxes, search fields, switches (`"true"`/`"false"`), dates, dialogs, and settle |
