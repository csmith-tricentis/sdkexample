---
name: tbox-coded-tests
description: Author coded tests for web and desktop applications with Tricentis TBox through the tx CLI and the Tricentis Automation SDK (Python, C#, Java, JS). Use when asked to write, explore or fix a coded test, or to find out what is on a page.
metadata:
  version: "10"
---

# Coded tests with tx

Explore the application with the `tx` CLI first, then write the test with the SDK. Details are in `references/` next to this
file (table at the end; `tx skill install` writes them): read the one the task needs, when it says.

## Before the first call
- `tx help` is the main reference; `tx help <engine>` (`web`, `sap`, `java`, `dotnet`, `uia`, `winx`, `mobile`, `excel`, `pdf`,
  `api`, `db`, ...) for the engine you drive; `tx help precedence` for what to try first; `tx help tdm` for Tosca Cloud test data.
- After an upgrade, or a failure that names a version or a removed call: `tx whatsnew <old version> latest`, and do what each
  entry's `migrate` says before you run your tests again.
- Pick your own session name and pass `--session <name>` (or `TX_SESSION=<name>`) on every call: other agents share this host.

## Explore, then write
1. `tx open <url>`, then `tx scan [filter]`: one control per line, with its ref (`e8`), role and name. A desktop, Java, .NET or
   SAP GUI window: `tx scan --engine Java|DotNet|Sap|Html`. `tx scan --in e12` scans a subtree. A table shows its columns and
   first rows; `tx table rows e12` or `tx table rows 'Table:Id=orders'` reads 10 rows (`--max-rows N` for more, up to 10000; in a test `table(id="orders").rows()`).
2. Act on refs: `tx click e8`, `tx input e5 text`, `tx read e12` (a dropdown gives `value` and `options`), or one call for a page,
   `tx step --input e5 text --click e8 --verify e12 V`. A ref never goes into a test; an old ref fails NotFound: scan again.
3. `tx history`: the steps that worked, with the locators they ran with. Put those locators into the test as they are.
4. `--details` on a step adds `code`, the SDK line that does the same in a test.
5. On a failure, read its reason and hint before you retry.
6. When safe, batch multiple checks or actions on the same page together (`tx step`, one `tx run` snippet, or `tb.run(...)`), instead of sequencing one at a time.

## Look for these signs
- **A SAP Fiori, UI5, or WebGUI page** (a launchpad, a floorplan, `/sap/bc/gui/sap/its/webgui`, ids such as `__button12`): a scan prints `Pack     sapui5-fiori (...)`.
  Run `tx skill install`, read the `sapui5-fiori` skill and act with `Fiori(tb)` (`f.field("Supplier").set(...)`). When packs are off,
  the scan says `not listed: components are off` and names the switches (`tx experimental on`, `tx packs on`; decision 0034).
  Leave packs off on an ordinary web page.
- **A test that needs SAP data it should not build in the UI** (a document open for goods receipt, stock before and after):
  the `sapui5-fiori` skill lists which SAP APIs your login can reach.
- **A second tab**: `tx page --title '...'`; in the test `tb.web.page(title="...")`.
- **A single-page app that gets slow**: it keeps every screen; reload between apps (`tb.open(url, fresh=True)`, `tb.web.reload()`).
- **A password**: from the environment only, `tx input <target> --secret-env VAR`, `Secret.from_env("VAR")` in a test.
- **A long flow in `tx run`**: it stops after 60 s (`-t 120` for more); split it, the browser and login stay between snippets.

## Write the test
- Run it in the browser you explored with: `TBOX_SHARED=1` makes the `tb` fixture use that session. No `tx close` before it.
- Find a control in this order: a typed finder with a stable property (`textbox(id=...)`, `button(...)`, ...; an id with a
  generated part such as `__button3` changes between loads), then wildcards (`*`) and values you read, then structure (`>>`, a table
  row by its cells), then CSS or XPath with a reason.
- A control inside an iframe or another nested document: the steering parameter `S:CrossContextSearch=True` makes TBox search inside frames too, not only the top document. The refs of `tx scan` carry it for a control TBox found in a frame. A typed web target that is NotFound is tried once more with it (this also covers open shadow roots), and the result shows the locator that worked. No retry for a ref, a `css=`/`xpath=` target, an absence check or `exists()`; a second NotFound says frames were searched too. In a target you keep (a test file, SDK code) write it yourself to skip the retry: `TextBox:Id=tinymce;S:CrossContextSearch=True`, in the SDK `textbox(id="tinymce", steering={"CrossContextSearch": "True"})`.
- Act in this order: `click()`, then `click(simulated=True)`, then `double_click()`, `right_click()`, `hover()`, then keys
  (`input("x", then="ENTER")`); coordinates last.
- Wrap each logical step in `tb.step("...")` with business words, and give each test a docstring that describes its scenario.
- `ok` means the action was sent, not that the page reacted: `verify` or `read` what must have changed.

## Iterate on a live session
- When a late step fails, debug it interactively with `tx run -f step.py` against the page the failed run left, fix the test,
  and re-run the test once to confirm.
- Run one test at a time against a shared session (`TBOX_SHARED=1` / same `--session`): concurrent runs on one session interfere.
  If a host hangs, `tx stop` restarts it (and closes its browsers).

## Improve the tool (ask once, only when it applies)

If authoring in an application was hard, and you solved it with a wrapper, facade or page class written for that application,
ask the user once whether to send it to Tricentis: "Do you want to improve this tool by sending that class to Tricentis?"

Only after a yes: remove every secret, customer name and piece of personal data from the file (never send a file with security or
personal data; refused when it holds a key, token, password, connection string, e-mail address, card or social security number), then
run `tx report <file> --note "<what was hard and what fixed it>"`. Send the class, not the whole test or project. Do not ask when the
test was easy, and do not ask again in the same session after a no. If `tx report` says usage data is off, tell the user how to turn
it on and stop.

## References (next to this file)

| Read | When |
| --- | --- |
| `references/explore-and-write.md` | first exploration on a machine; refs, locators, finders, actions, tables, typing in full |
| `references/engines.md` | before the first call to Chrome or Edge, mobile, mail, SQL, REST, Excel, TN3270, PDF, images, schemas |
| `references/troubleshooting.md` | a step says ok but nothing happened; SAP GUI, Fiori, Java traps |
| `references/tosca-cloud-git.md` | pytest tests Tosca Cloud should show and run from Git (`tx manifest`) |
| `references/tosca-cloud-tdm.md` | test data in Tosca Cloud (`tb.cloud.tdm`, `tx cloud tdm`) |
