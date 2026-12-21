# Engines and channels

Read this when you drive an engine for the first time: read the section of that engine before the first call to it.
`tx help <engine>` has the syntax.

## Contents
- Web
- Mobile
- API
- SQL
- Excel
- PDF
- XML and JSON
- Mail
- Image
- Terminal

## Web
- Desktop Chrome or Edge on Windows: `tx open <url> --driver extension --browser chrome`.
- It needs the Tricentis browser extension, enabled once.
- When `tx open` says the extension is not installed or not enabled, run `tx browser install-extension --browser Chrome`.
- Give its `instruction` to the user as it is. They enable the extension once in the page it opens.
- Run `tx browser install-extension --browser Chrome --check` until it prints `enabled`. Then retry `tx open`.
- Do not click the toggle yourself.
- Never kill the user's browser.
- `TX_EXTENSION_CHECK=0` skips the check for a custom user data folder.
- `tx dialog accept [--text <t>]` and `tx dialog dismiss` answer a JavaScript alert, confirm or prompt. Every call fails until one is run.
- SDK: `page.accept_dialog()`, `page.dismiss_dialog()`.
- `tx console-log start` and `stop` capture the browser console.
- `tx verify-links` checks the links of a page.
- `tx scroll T --into top` scrolls a control into view.
- Scrolling inside a frame is not supported. TBox reports ok without scrolling.
- A step scrolls its control to the center again. Put `S:ScrollingBehavior=Top` on the step's target when the position matters.
- `table.verify_snapshot("orders", ignore_columns=["Date"])` compares a table with a baseline. Run `tx help table` for the CLI form.
- A snapshot compares position and exact text only.

## Mobile
- A hybrid app is one session. `tx mobile webview` makes the webview the page.
- Take the targets `tx scan` prints. A control in an iframe or an open shadow root carries `S:CrossContextSearch=True`.
- `tx mobile webviews` lists the webviews. `--name` picks one.
- A webview step takes seconds on a device cloud. Put a form's inputs into one `tb.steps([...])`.

## API
- `tx api GET <url> --query q=1`.
- `tx api POST <url> --header Content-Type:application/json --body '{"a":1}'`.
- SDK: `tb.api.request("GET", url, query={"q": "1"})` with `.status`, `.body` and `.headers`.
- It needs no browser.
- A 404 is returned, not raised.
- TLS accepts every certificate.
- An Authorization header may end up in TBox's own logs.
- `tx history` shows secret-looking header values as `***`.
- It is experimental. Run `tx experimental on`.

## SQL
- `tx db query --provider sqlite --connection-env DB_CS "select id, name from users"`.
- `tx db execute ...` prints the rows affected.
- SDK: `tb.db.query("sqlite", Secret.from_env("DB_CS"), sql)` with `.columns`, `.rows` and `.row_count`.
- Keep the connection string in an environment variable.
- Cells are text.
- There is no parameter binding.
- TBox retries a failed statement. A statement that fails after a side effect may run twice.
- Make writes idempotent, or check before you write.
- TBox's result message shows the server and database. The password is masked.

## Excel
- It needs Windows and an installed Excel.
- `tx excel read --file book.xlsx --sheet Data --range A1:C10` prints tab-separated cells.
- Without a range it reads the used range.
- `tx excel write --file book.xlsx --sheet Data --cell B2 --columns 2 a b c d` fills from B2 row by row, 2 cells per row, and saves.
- SDK: `tb.excel.read(file, sheet, range)` and `tb.excel.write(file, sheet, cell, values)`.
- A formula cell reads as its result.
- Each call opens and closes the workbook. Do not run it on a workbook that is open in Excel.

## PDF
- `tx pdf text --file a.pdf [--page 2] [--password-env VAR]` prints the text of each page.
- Filled-in form field values are part of the text.
- `tx pdf compare --file out.pdf --baseline ref.pdf [--mode text|pages|image]` prints `equal` or `differs:`. Exit 1 means it differs.
- `--out-dir` keeps the failed pages and the HTML diff.
- `tx pdf links --file a.pdf [--verify]` and `tx pdf barcodes --file a.pdf [--type qr]` print one value per line.
- SDK: `tb.pdf.text`, `page_count`, `compare`, `links`, `barcodes`.
- Pass a password with `Secret.from_env("PDF_PW")`.
- There are no form field names, and no password for links and barcodes.

## XML and JSON
- `tx xml validate --file out.xml --xsd s.xsd` prints `valid` or `invalid:` with the violations. Exit 1 means invalid.
- `tx json validate --file out.json --schema s.json` does the same for JSON.
- SDK: `tb.xml.validate(file, xsd)` and `tb.json.validate(file, schema)`. Both return `valid` and `message`.

## Mail
- `tx mail wait --server S --username U --password-env MAIL_PASSWORD --subject "*reset*" --timeout 60000`.
- It prints subject, sender, body and attachments.
- SDK: `tb.mail.wait(...)` with `.text`, `.html` and `.attachments`.
- Filters match the whole value. `*` is the wildcard.
- Two matches fail. Use a unique subject or token per run.
- `date` is ISO 8601 with the offset.
- It only reads.
- It supports IMAP and POP3 with a password only. No Office 365, Gmail or Exchange OAuth.
- Certificates are not checked.
- A mail without a Cc header fails in the engine.

## Image
- `tb.image.screen().button("go.png")` finds a control by a reference image on the whole screen.
- It runs on Windows, matched on this machine.
- Crop the PNG DPI-aware at the screen's scale.
- A control that changes its look on hover or focus is not found. Crop its resting look.
- CLI: `--root Screen 'Button:image=C:\shots\go.png'`.
- Use a typed finder of an engine first.

## Terminal
- `tx terminal connect <server> <port>` fails at once when the server does not answer.
- `tx terminal screen` prints the screen.
- `tx terminal input --label Userid alice` writes a field and sends no key.
- `tx terminal press enter` sends a key. Others: `pf1` to `pf24`, `tab`, `clear`.
- `tx terminal read --label Userid` reads a field.
- `tx terminal wait "Welcome"` waits for text.
- SDK: `screen = tb.terminal.connect(server, port)`, `screen.field(label="Userid").input("alice")`, `screen.press("enter")`, `screen.wait("Welcome")`, `screen.text()`.
- Not covered: TLS, TN5250 and PA keys.
