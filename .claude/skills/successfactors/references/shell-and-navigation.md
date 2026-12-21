# Horizon Shell, Global Search, and Navigation

Read this when you sign in, navigate the Horizon shell, or use the global action search.

## Sign-in (`sf.login`)
- SuccessFactors login pages use classic SAPUI5 inputs (`User Name`, `Password`, `Log in`).
- Always pass credentials via `os.environ["SUCCESSFACTORS_USER"]` and `Secret.from_env("SUCCESSFACTORS_PASSWORD")`:
  ```python
  sf.login(os.environ["SUCCESSFACTORS_USER"], Secret.from_env("SUCCESSFACTORS_PASSWORD"))
  ```
- `sf.login()` checks whether the session is already authenticated; if so, it returns immediately without touching the login form.
- Note that `tb.web.page().url()` is a **method** (call with parentheses), and Latest Home loads at `/sf/start` or `/sf/intent/Homepage-display`.

## Horizon Side Navigation (`sf.navigate`)
- `sf.navigate(menu_path)` opens modules through the Horizon side navigation menu while preserving `_s.crb` session tokens.
- Supports both top-level items and `"Parent > Child"` sub-item paths:
  - `sf.navigate("My Employee File")`
  - `sf.navigate("Directory")`
  - `sf.navigate("Goals")`
  - `sf.navigate("Reporting")`
  - `sf.navigate("Recruiting > Job Requisitions")`
  - `sf.navigate("Succession > Talent Pools")`
- Passing a parent group that has no direct page (such as `"Recruiting"` or `"Succession"`) returns an error listing the valid `"Parent > Child"` paths.

## Global Action Search (`sf.search` / `sf.search_box`)
- The Horizon header embeds a scoped Shadow DOM search bar (`ui5-shellbar-search-xweb-global-header`, `data-help-id="bizxHeaderSearchField"`).
- Plain DOM `.value = ...` does not open the suggestion popup; `sf.search(query, target=...)` dispatches a composed `InputEvent` inside the shadow input, polls for async `ui5-search-item*` results, clicks the matching item, and waits for the destination route to settle.
- Examples:
  - `sf.search("My Employee File")` -> opens People Profile
  - `sf.search("Org Chart")` -> opens Company Org Chart
  - `sf.search("Manage Data")` -> opens MDF Manage Data
  - `sf.search("Picklist Center")` -> opens Picklist Center
- When multiple suggestions match, pass `target` to select the exact suggestion text, or inspect options first with `sf.search_box.suggestions("Org")`.

## Latest Home (`sf.home`, `sf.quick_action`)
- `sf.home()` clicks Home in the Horizon header and waits for Latest Home (`/sf/start` or `/sf/intent/Homepage-display`) and Quick Links to hydrate.
- `sf.quick_action(name)` clicks Home Quick Actions (e.g. `Request Time Off`, `Clock Time`, `View Settings`) and Company Quick Links (e.g. `Pending Workflows`, `Team Absence Calendar`, `Time Sheet`).
- If the dismissible welcome banner (`View Settings`) is gone, `sf.quick_action("View Settings")` automatically falls back to the permanent Home Page Settings gear (`Personalize your home page experience`).

## Org Chart (`sf.org_chart`, `sf.section`)
- Org Chart exposes Horizon tabs (`Org Chart`, `Position Org Chart`, `Company Structure Overview`, `Directory`, `Resources`).
- Switch tabs with `sf.section("Position Org Chart").open()` or `sf.section("Directory").open()` (automatically waits up to 8 s for tabs to mount after navigation).
- `sf.navigate("Org Chart")` waits for the route transition to leave the prior page, and `sf.org_chart()` waits bounded for real org chart cards to mount, returning structured `SuccessFactorsOrgNode` entries with distinct `.name`, `.title`, and `.detail`.
