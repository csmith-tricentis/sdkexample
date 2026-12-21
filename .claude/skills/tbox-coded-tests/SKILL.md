---
name: tbox-coded-tests
description: Guides writing coded tests for web, desktop, mobile and API applications with the tx CLI and the Tricentis Automation SDK (Python, C#, Java, JS). Use when asked to write, explore or debug a coded test, when a step fails with NotFound, MultipleFound or a verify mismatch, when a step returns ok but nothing happened, when the tx host hangs, or after upgrading the SDK or tx.
metadata:
  version: "16"
---

# Coded tests with tx

Explore the application with `tx`, then write the test with the SDK.
`tx help` is the syntax reference. Run `tx help <engine>` for your technology and `tx help precedence` for what to try first.
This skill holds the rules and traps. The technology skills (end of this file) hold the rest.

## Always
- Pick your own session name; pass `--session <name>` (or set `TX_SESSION`) on every call. Other agents share the host.
- Read the header lines of every `tx scan`. A `Skill` line names the technology skill for this engine.
- Installed technology packs are on by default. A `Pack` line on `tx scan` or `tx run 'scan()'` means: if `not installed`, install the named pack and run `tx skill install`; if installed, read its skill and use `tx run 'scan()'` or `tb.components()`. Use `tx packs`, `tx whatsnew --pack <name>`, `tb.scan(raw=True)`, or `tb.use_packs("off"|"on"|"<pack>")`.
- Put the locators from `tx history` into the test as they are.
- After every action, `verify()` or `read()` what must have changed. `ok` only means the action was sent.
- Read the reason and hint of a failed step before you retry.
- After a run, `tx review` lists passes that checked nothing (`tx config set strict all`: errors).
- Pass secrets with `--secret-env VAR` and `Secret.from_env("VAR")`.
- Wrap each business step in `tb.group("...")`. Give every test a docstring describing its scenario.

## Ask the user first
- `tx stop` and `tx close --all` end every agent's sessions.
- `tx report`: if a wrapper, facade or page class solved a hard authoring problem, ask the user once whether to send it to Tricentis. After a yes only, strip every secret, customer name and personal data, then run `tx report <file> --note "<what was hard and what fixed it>"`. Send the class, not the test. Never ask again after a no.

## Never
- Put a ref (`e8`) in a test file.
- Type a password into a command or a test.
- Run `tx close` before pytest when the test shares your session.
- Send keys to a button, a link or a table row. Use `click()`.

## Explore, then write
1. `tx open <url>`, then `tx scan [filter]` lists the controls with ref, business type and name.
2. Act on refs: `tx click e8`, `tx input e5 text`, `tx read e12`.
3. Batch a page or flow with `tx steps --input e5 text --click e8 --verify e12 V`.
4. Scan again after a step that changes the page. Scan one part: a filter or `--root <ref>`.
5. Run `tx history` and write the test from its locators.
6. Run the test on your open browser: set `TBOX_SHARED=1` and `TX_SESSION=<name>` for pytest.

`--root <root>` points a command at a window, a root ref (`w2`) or `mobile`. A window can come before the command, such as `tx sap window "<title>" scan`: `tx help roots`. Each technology skill shows its root.

Read [references/explore-and-write.md](references/explore-and-write.md) before you write a test's finders.

## NotFound
- A ref lives until a rescan drops its control. Scan again.
- Several tabs or windows: pick one with `tx page --title '...'` or `--root`.
- A control in an iframe or an open shadow root needs `S:CrossContextSearch=True`.

## MultipleFound
More than one control matched. `matches` lists them with the properties that differ.
A match ref replays the same locator; it does not help.
Pick the first fix that works; re-run the step after each:
1. Add a property only the wanted match has, and that is stable: `Id=save`, `test_id=`, `aria_label=`. Skip generated ids such as `__button3`.
2. Web only: anchor the locator in a stable parent container, `Id=cart >> Button:InnerText=Remove`. A parent without the child gives NotFound.
3. Wildcard the stable part of a value: `Id=save-*`, `text="Orders (*)"`.
4. Add `index=N` only when the order of the matches is fixed.

To count matches without failing: `tx count <target>` or `count()`.

## Ok, but nothing happened
- Read `Enabled` and `Visible` of the target: it may be covered, disabled, a header row or a hidden input.
- Check the active tab: `tx pages`.
- Answer a blocking dialog with `tx dialog accept` or `tx dialog dismiss`.
- Try `click(simulated=True)`, or click the visible label of a hidden checkbox.
- On a web input that ignores `set`, use `--typing-mode keys` with `--then ENTER`.

Read [references/troubleshooting.md](references/troubleshooting.md) for the full checklist.

## The host hangs
- A native alert, confirm or prompt blocks every call. Answer with `tx dialog accept`.
- Check `tx status`.

## After an upgrade
- Run `tx whatsnew <old version>`. It lists breaking and removed changes with migrate lines (`--all`: the rest).
- Apply every migrate line before you rerun your tests.
- Run `tx skill install` again to refresh the skills.

## SDK names per language
The skills show Python. Other languages use the same calls with these names:

| Concept | Python | C# | Java | JS |
| --- | --- | --- | --- | --- |
| Open a session | in a test only `def test_x(tb):`, else `TBox.session()` | `TBox.Session(new SessionOptions { Headed = true })` or `TBoxTest.Tb` | `TBox.session(SessionOptions.builder().headed(true).build())` or `TBoxExtension` | `TBox.session({ headed: true })` or `withTBox` |
| Close | `with TBox.session() as tb:` | `using var tb = TBox.Session();` | `try (var tb = TBox.session())` | `try { ... } finally { tb.close(); }` |
| Locator | `page.button(id="go")` | `page.Button(new Identify { Id = "go" })` | `page.button(Identify.builder().id("go").build())` | `page.button({ id: 'go' })` |
| Action options | `click(simulated=True)`, `input("x", then="ENTER")` | `Click(new ClickOptions { Simulated = true })` | `click(ClickOptions.builder().simulated(true).build())` | `click({ simulated: true })` |
| Properties | `tb.web`, `tb.last_failure.fail_reason` | `tb.Web`, `tb.LastFailure.FailReason` | `tb.getWeb()`, `tb.getLastFailure().getFailReason()` | `tb.web`, `tb.lastFailure.failReason` |
| After a pass | `tb.last_failure` is None | `tb.LastFailure` is null | `tb.getLastFailure()` is null | `tb.lastFailure` is undefined |
| Secret | `Secret.from_env("VAR")` | `Secret.FromEnv("VAR")` | `Secret.fromEnv("VAR")` | `Secret.fromEnv("VAR")` |
| Expression | `V.regex("[0-9]+")` | `V.Regex("[0-9]+")` | `V.regex("[0-9]+")` | `V.regex('[0-9]+')` |
| Group | `with tb.group("Log in"):` | `Group("Log in", () => { ... });` in a `TBoxTest` | `TBoxExtension.group(tb, "Log in", () -> { ... });` | `group(tb, 'Log in', () => { ... })` from `.../fixture` |
| Several steps | `tb.steps([c.spec.click()])` | `tb.Steps(new[] { c.Spec.Click() })` | `tb.steps(List.of(c.getSpec().click()))` | `tb.steps([c.spec.click()])` |
| Error | `TBoxError` with `.kind` | the jsii exception; the message starts with the kind | `RuntimeException`; the message starts with the kind | `TBoxError` with `.kind` |

## Technology skills
Install with `tx skill install`. Read the pack skill a scan header names.

| Skill | Read when |
| --- | --- |
| `tbox-setup` | first sign-in, skill install, test metadata for Tosca Cloud |
| `tbox-web` | a web page in any browser |
| `tbox-sap-gui` | SAP GUI windows and transactions |
| `tbox-java` | Java Swing or AWT programs |
| `tbox-windows` | UIA, Win32, .NET, image-based and TN3270 terminal |
| `tbox-mobile` | phone browsers and hybrid apps |
| `tbox-api-data` | REST, SQL, Excel, PDF, XML, JSON, mail, Tosca Cloud test data |
