---
name: tbox-api-data
description: "Covers non-UI test steps with tx: REST API, SQL databases, Excel, PDF, XML and JSON schema checks, mail, and Tosca Cloud test data (TDM). Use when a test calls an API, queries a database, reads or writes a workbook, compares a PDF, waits for an email, or needs test data from Tosca Cloud, or when `tb.cloud.tdm` or `tx cloud tdm` is involved."
metadata:
  version: "16"
---

# API, file, database and test data with tx

Syntax: `tx help api|db|excel|pdf|xml|json|mail|tdm`.
Read [references/engines.md](references/engines.md) (API, SQL, Excel, PDF, XML and JSON, Mail) for limits and traps.
Read [references/tosca-cloud-tdm.md](references/tosca-cloud-tdm.md) for test data.

## Rules for all of them
- Keep passwords and connection strings in environment variables: `--password-env`, `--connection-env`, `Secret.from_env("VAR")`.
- Except for REST and TDM, they run on Windows only.
- Parse XML and JSON with your language's own library.

## REST
- No browser is needed.
- A 404 is an answer, not an error.
- TLS accepts every certificate.
- `tx api` is experimental. Run `tx experimental on` first, and ask the user.

## SQL
- There is no parameter binding.
- TBox retries a failed statement. Make writes idempotent.

## Excel
- It needs Excel installed.
- Each call opens and closes the workbook. Do not target a workbook that is open in Excel.

## Mail
- Use a unique subject or token per run. Two matches fail.
- It supports IMAP and POP3 with a password only. No OAuth.

## Test data
- It needs `tx auth`.
- `find()` reads and leaves the row. `next_row()` takes a free row and marks it used. `add()` writes a row.
- A misspelled data set or column is created, not rejected. Check the names.
