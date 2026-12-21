# Writing the test after exploring

Read this when you write the finders and actions of a test after exploring.
The explore loop and the failure rules are in the `tbox-coded-tests` skill. Syntax is in `tx help <engine>` and `tx help precedence`.

## Contents
- Scans
- Refs
- Finders
- Actions
- Values
- Evidence in Tosca Cloud

## Scans
- A scan shows at most 200 controls. Its last line says how many it hid.
- Narrow it with a filter, `--business-type` or a larger `--limit`.
- `tx scan e12` shows the properties and the locator of one control; `tx scan e8 e9 e10` reads several in one call.
- A step prints no page line. Add `--page-details` to a click that may navigate.

## Refs
- A ref (`e8`) acts on a control of the last scan.
- A rescan keeps the ref of a control that is still there.
- A rescan drops the refs of controls that are gone. They fail with NotFound: scan again.
- A ref belongs to the window or screen it was scanned in.
- A ref never goes into a test file or a `>>` chain, and `--root` takes a ref only on `tx scan --root e12`, to scan its subtree.

## Finders
- Run `tx help precedence` for the order.
- Use the typed finder that matches the control: `textbox()`, `button()`, `link()`, `combobox()`.
- Use `element()` or a plain `Id=` target only when no typed finder fits.
- `?` is not a wildcard. Use `*`.
- Address a table row by its cells, not by its position.

## Actions
- Run `tx help precedence` for the order.
- Buttons, links and rows get `click()`, never keys.
- `tb.desktop.keys` is the last resort.
- A list box takes `select(["a", "b"])`. A combo box takes one item.
- A tree takes its path: `tree(id="...").select(["SAP Menu", "Logistics", "Create"])`.
- A click at coordinates needs `simulated=True`.

## Values
- Count matches with `count()`. Assert with `verify(5, prop="ResultCount")`.
- Cut part of a value with the language's regex after `read()`.
- In the CLI, pipe it: `tx read T | grep -oE '[0-9]+'`.
- `table.rows()` reads a table as text.
- A table scan shows `Row:index=1` as the header row.

## Evidence in Tosca Cloud
- Wrap each business step in `tb.group("...")`.
- Name steps and checks in business words.
- Give every test a docstring that describes its scenario.

## Keep runs fast
- Scan once per page, not before each step.
- `tx run` stops a snippet after 60 s. Use `--timeout 120000` (milliseconds; the default is 60000) for more.
- Split a long flow into several snippets. The browser and the login stay between them.
- Run one test at a time against a shared session.
