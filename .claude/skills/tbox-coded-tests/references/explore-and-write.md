# Exploring with tx and writing the test, in full

Read this before your first exploration on a machine, when a ref, a locator or a step behaves in a way `SKILL.md` does not explain, and before you write a test's finders and actions.

## Help and upgrades

Explore the application with the `tx` CLI first, then write the test with the SDK. `tx help` is the main reference and is engine-neutral; run it before your first call, then `tx help <engine>` for the engine you drive (`web`, `sap`, `java`, `dotnet`, `uia`, `winx`, `mobile`, `excel`, `image`, `pdf`, `xml`, `json`, `mail`, `api`, `db`): how to open it, its root and its tools. `tx help` also lists topics: `tx help tdm` (alias `testdatamanagement`) is the test data of Tosca Cloud, which has its own reference, `tosca-cloud-tdm.md`; `tx help table` and `tx help precedence` are tables and what to try first.

### After an upgrade: `tx whatsnew`

When tx or the SDK was upgraded, or a call fails with a message that names a version or a removed call, run `tx whatsnew <old version> latest` (`tx whatsnew` alone lists what is newer than this tx). It needs no sign-in and no host and answers JSON: each entry has `kind` (`breaking` and `removed` first), `what` and, when there is something to do, `migrate`. Do what `migrate` says to your tests before you run them again. `--kind breaking` keeps one kind; `--text` is for a person.

## Explore, then write

1. `tx open <url>`, then `tx scan [filter]` to see the controls as a tree: one control per line, indented below its parent, with its ref (`e8`), role and name (a web page, a desktop or Java window, SAP GUI and a mobile screen alike). A scan shows at most 200 controls (`--limit N`); when it cut the tree its output ends with how many are not shown: use a filter, `--role` or a larger `--limit`. `tx scan --in e12` shows the subtree under a ref. A Java, .NET, SAP GUI or desktop-browser window: `tx scan --engine Java|DotNet|Sap|Html` (SapEngine, JavaEngine, DotNetEngine work too, any case; no title; with several windows it lists the root refs and `--in` targets); `tx scan w2` scans a root by its root ref (`tx page --list` shows the tabs'). `tx screenshot <file.png> --in '<window target>'` takes the desktop's active window.
2. Act on the refs of a scan: `tx click e8`, `tx input e5 text`, `tx read e12`, or `tx step --input e5 text --click e8 --verify e12 V` (one call per page, or a whole flow). TBox identifies that one control and the step runs with the locator it gives; the result gives it back as `locator` (the target) and `code` (the SDK line): take that into the test. `tx scan e8` shows what TBox reads of a control and its locator. Ref numbers keep counting up and a ref lives until a rescan of its page or window drops the controls that are gone (a control that is scanned again keeps its ref; an old ref fails with NotFound: scan again), runs under the window or screen it was scanned in, and is never part of a test file, not part of a `>>` chain, and not with `--in`. When a step fails with `NotFound` on a ref, TBox no longer has it: scan again. `verify` waits and returns what it saw (`tx verify T 'Orders (*)'` prints `value`; in the SDK `count = header.verify("Orders (*)")`). A step prints no page line: add `--page-details` to a click, keys or select that may navigate (title and URL).
3. Before you write the test, run `tx history`: the steps that worked, with the locators they ran with (a ref step is recorded by its locator, never by its ref). Use those locators in the test as they are.
4. A step prints lean output: `ok`, the value it read and each passed step as `ok`, `action` and `durationMs`; a failed step keeps its full entry. Add `--details` to also get `code`, the SDK line that does the same in a test, and every step's full entry.
5. When a step fails, read the failure's reason and hint before you retry; a NotFound or MultipleFound lists no candidates, so scan again and pick a ref, or write the locator again.
6. Scans list plain controls. On a SAP Fiori or UI5 page (a launchpad, a floorplan, or a wall of generated ids such as `__button12`), scan with `tx run 'scan()'` (when packs are enabled, components are listed automatically; packs are experimental: they may change or go in any release, decision 0034). The first line names the pack, `Pack     sapui5-fiori  (...; read the sapui5-fiori skill)`: run `tx skill install` and read that skill, then act by name, `tb.component("Supplier").set(...)`. While they are off, a scan of a page a pack claims prints one line, `Pack     sapui5-fiori  (not listed: components are off; run ...)`: only then run the switches it names (`tx experimental on`, `tx packs on`) and scan again. Leave packs off on an ordinary web page. `tx packs off` returns the next scan to plain controls. A test already written with `component()` keeps working after that. `tx packs` prints which it is.

- Each agent picks its own session name and passes `--session <name>` (or sets `TX_SESSION=<name>`) on every `tx` call: other agents on the machine use tx too, and every name is a browser of its own. `tx status` lists the sessions, `tx close --all` ends yours and everyone's CLI sessions.

## Keep the runs fast and the browser alive

- Scan a page once, not before each step. A full scan takes seconds and prints pages of output: after a step that changes the page, run `tx scan` again, and for one part of the page scan that part (a filter, or `tx scan --in <ref>` for a subtree).
- A single-page app keeps every screen it opened, so its browser memory grows, and after many screens or apps the tab can crash. Between apps in one test, reload the page: `tb.open(url, fresh=True)` opens it again from the start, and `tb.web.reload()` reloads the current page. Both keep the login.
- A password comes from the environment: `tx input <target> --secret-env VAR`, or `Secret.from_env("VAR")` in a test or a `tx run` snippet.
- `tx run` stops a snippet after 60 s; `tx run -t 120` allows more. Split a long flow into several snippets, one per part, since the browser and the login stay between them.

## Write the test

- Run the test in the browser you explored with: with `TBOX_SHARED=1` the `tb` fixture uses the session `tx` and `tx run` use and leaves it
  open, so `pytest` starts on the page and login you have. Do not run `tx close` before it: that closes the browser, and a login goes with it.
- Finding a control, in this order (`tx help precedence`):
  1. The typed finder that matches the control, with a stable property (`id`, `name`, `test_id`, `aria_label`; `name` and `aria_label` are the HTML attributes, not the visible label, and an id with a generated part such as `__clone12`, `__button3` or `__xmlview5` changes between page loads, so take `inner_text` or a stable part of the id with `*` instead): `textbox()`, `combobox()`, `editablecombobox()`, `listbox()`, `button()`, `checkbox()`, `link()`, `image()`, `label()` (`TextBox:`, `ComboBox:` in the CLI). `element()` or a plain `Id=` target only when no typed finder fits.
  2. Wildcards and values read from the page: `*` matches any text (`?` is not a wildcard), `inner_text="Orders (*)"`, or a value you `read()` first.
  3. Structure: a parent or child (`>>`), a table row or cell (`table()`): a row by its cells, `table(...).row(where={"Status": "Shipped"}).cell("Order")`, not by its position.
  4. CSS, then XPath, each only with a reason: say why no property above works.
- Acting, in this order:
  1. `click()`, TBox's invoked click, the default.
  2. `click(simulated=True)` (`tx click --simulated`), the mouse click, for a hover menu, a `mousedown` handler or a drag.
  3. `double_click()` (`tx double-click`), `right_click()` (`tx right-click`), `hover()` (`tx hover`).
  4. Keys: `input("Berlin", then="ENTER")` (`--then ENTER`) for text and a key in one step. Buttons, links and rows get `click()`, never keys; `tb.desktop.keys` is the last resort.
  5. A click at coordinates, only at the very end: `click(simulated=True, position={"x": 10, "y": 20})` (`tx click --simulated --at 10,20`) lands 10 px right and 20 px down from the control's top-left corner (a canvas, a map, a slider; without `simulated` it is an error).
- Several items of a list box: `select(["a", "b"])` (`tx select T a b`). A table row: `table.row(index=1).select()` (`tx select 'Table:... >> Row:explicit=$1'`, TBox's `{SELECT}`; `click()` on a SAP row selects nothing; `click()` on a SAP tab or menu item is TBox's invoked click, `X`, which switches the tab and opens the item). A CLI step on a Table without `HeaderRow` gets `HeaderRow=1` like the SDK's `table()`, so `$1` is the first data row. A tree by its path: `tree(id="...").select(["SAP Menu", "Logistics", "Create"])` (`tx select 'Tree:RelativeId=<id>' 'SAP Menu' Logistics Create`); TBox expands the levels and double-clicks the last (on the SAP menu it opens the transaction).
- Part of a value (an order number in a message): `read()` it and cut it with the language's own regex (Python `re`), not a TBox expression. In the CLI, pipe it: `tx read T | grep -oE '[0-9]+'`.
- Typing: `set` is the default; switch to `typing_mode="keys"` (`--typing-mode keys`) only when an input does not work with it (React controlled inputs).
- Anything that looks like a table: `table()` and `content()`. A scan's `Row:index=1` is the header row. Several tables on the page (a sticky header is often a copy) fail as MultipleFound on the Table: pick one with `table(index=2)`, an id or css. `InnerText` is raw page text, so check it with `V.like` or `V.regex`, or read the cells.
- The test's evidence in Tosca Cloud: wrap each logical step in `tb.step("…")`, name each step and check in business words, and give each test a docstring that describes its scenario.
