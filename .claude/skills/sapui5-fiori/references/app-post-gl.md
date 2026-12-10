# sapui5-fiori: Post General Journal Entries (`#AccountingDocument-postGLDocument`)

Read this reference when a scan points here on the Post General Journal Entries app.

## Form and Line Items
- Header fields (`Journal Entry Date`, `Posting Date`, `Journal Entry Type`, `Company Code`, `Transaction Currency`, `Header Text`) all steer with `f.field(name).set(...)`.
- The line items list is an editable row list: `lines = f.editable_table("Line Items")`.
  - Check initial rows with `lines.items()` (`lines.total == 2`).
  - Fill rows by 1-based row number: `lines.set_row(1, {"G/L Account": "<debit G/L>", "Debit": "100.00"})`, `lines.set_row(2, {"G/L Account": "<credit G/L>", "Credit": "100.00"})`.

## Expanding Line Items & Coding Block (Cost Center, House Bank)
- Click `f.action("Expand All").click()` (or expand a line) to reveal the account-assignment / coding-block inputs (`Cost Center`, `Profit Center`, `House Bank`, `House Bank Account`).
- After expanding, scan once (`tx run 'scan()'`) to see the numbered field labels (`1.Cost Center`, `2.Cost Center`, `House Bank`, `House Bank Account`) and steer them with `f.field(...)`.
- Note: bank/sub-ledger fields (such as `House Bank` / `House Bank Account`) only render for bank G/L accounts after the G/L account and amount commit — wait for them after setting line 1/2.

## Posting & Verifying in Manage Journal Entries
- Click `f.action("Post").click()`, then read the posted document number from `f.dialog("Success").read()` and dismiss with `f.dialog("Success").action("OK").click()`.
- On `#AccountingDocument-manageV2`, `"Journal Entries"` is both a tab and the result table — `f.growing_table("Journal Entries")` resolves the table directly (and clear `Posting Date` if searching by document number + company code + fiscal year).
