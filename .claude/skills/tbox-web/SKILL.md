---
name: tbox-web
description: "Covers web authoring with tx and the Automation SDK: finders, locator choice, iframes and shadow DOM, tabs, tables, dialogs, single-page apps and the desktop browser extension. Use when driving a web page in Chrome, Edge or Firefox, when `tx open` fails, when a locator breaks on generated ids like `__button3`, or when a control sits in an iframe, a second tab or a table."
metadata:
  version: "16"
---

# Web authoring with tx

Syntax: `tx help web`, `tx help precedence`, `tx help table`.
Read [references/explore-and-write.md](references/explore-and-write.md) for the finder and action order, and [references/engines.md](references/engines.md) (Web) for dialogs, scrolling and the browser extension.
When `tx scan` or `tx run 'scan()'` prints a `Pack` line, install the pack if missing (`tx skill install` afterwards) and read that pack skill instead of writing raw locators for its widgets.

## SDK traps
- `TBox.session(...)` is a context manager: Python `with TBox.session(...) as tb:`, `using` in C# (IDisposable), try-with-resources in Java (AutoCloseable). The `tb` fixture closes it for you.
- Finders take keyword arguments. Never pass a bare string or `inner_text=`.
- `page.control("<BusinessType>", ...)` needs a business type first, such as `page.control("DatePicker", id="start")`. There is no `page.text()`. Use `page.element(...)`.
- Read the whole page text with `page.element(tag="BODY").read()`.
- Fill `os.environ` before you import `tricentis_automation`. Load `.env` with stdlib only.
- Extra browser flags such as incognito: `TBox.session(browser_args=["--incognito"])`, `$TBOX_BROWSER_ARGS` (`tx open` reads it too), or `tx open <url> --browser-arg --incognito` (repeatable).

## Locators
- Prefer `id`, `name`, `test_id` and `aria_label`.
- `name` and `aria_label` are the HTML attributes, not the visible label.
- An id with a generated part (`__clone12`, `__button3`, `__xmlview5`) changes between loads. Use `text=` or wildcard the stable part.
- The wildcard is `*`. `?` is not a wildcard.
- Address a table cell by its row values, not by position: `table(...).row(where={"Status": "Shipped"}).cell("Order")`.
- Use `css=` or `xpath=` only when no property works, and say why.
- Containers do not show in `tx scan`. Anchor with `Id=<id>` or CSS `#id` of the container: `Id=cart >> Button:InnerText=Remove`.

## Actions
- `click()` first. Use `click(simulated=True)` for hover menus, `mousedown` handlers and drags.
- Use `input("x", then="ENTER")` for text plus a key.
- A click at coordinates comes last.
- Set the text first. Switch to `typing_mode="keys"` only when the page ignores it, for example React inputs.

## Iframes, tabs, tables
- A control in an iframe or an open shadow root needs `steering={"CrossContextSearch": "True"}`.
- A link that opens a second tab: `tb.web.page(title="...")`. `tb.web.pages()` lists the tabs. CLI: `tx web page "<title>" read css=h1`.
- Several tables on a page fail as MultipleFound. A sticky header is often a copy of the table. Pick one by `id` or `index=2`.
- `InnerText` is raw page text. Check it with a wildcard string (`verify("*Total*")`) or `V.regex`, or read the cells.

## Single-page apps
- A tab can crash after many screens. Between apps in one test call `tb.open(url, fresh=True)` or `tb.web.reload()`. Both keep the login.

## Browser drivers
- Chrome or Edge on the CDP driver: `tx open <url> --driver cdp [--browser edge] [--browser-path <exe>] [--headed]`. It is headless by default and needs no extension.
- Desktop Chrome or Edge extension (Windows): `--driver extension --browser chrome|edge`. If it is missing, run `tx browser install-extension --browser Chrome` (`--check` to verify).
