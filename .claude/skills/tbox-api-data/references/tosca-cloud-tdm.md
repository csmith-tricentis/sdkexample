# Tosca Cloud test data (TDM)

Read this when a test's inputs or results should live in Tosca Cloud test data, or when you use `tb.cloud` or `tx cloud tdm`.
`tx help tdm` lists every CLI command.

## Basics
- `tb.cloud.*` and `tx cloud tdm` work in the user's Tosca Cloud tenant.
- They need `tx auth`. Without it every call fails and says to run it.
- Keep a test's inputs and results in test data, not in the test file.
- A data set is a table in a workspace: named columns and rows.
- Column types are text, number, date and boolean.
- A row is free or used. A used row is red on the Test data page.
- Rows are dicts. Use the names the Test data page shows.
- Never write expression syntax or a token in a test.
- Values come back as text: `"23"`, not `23`.
- In `where`, a number or boolean also matches a text column that holds it.

## In a test
- `find` returns the first row that matches and leaves it as it is.
  - `tb.cloud.tdm.find("Contacts", ["LastName", "City"], where={"City": "Vienna"})`
  - No match is `None`.
  - The test can run again and again.
- `next_row` takes the next free row and marks it used.
  - `tb.cloud.tdm.next_row("Contacts", ["LastName"])`
  - It fails when no row is free.
  - "Reuse data" on a row in the Test data page frees it.
  - `subset="Vienna only"` takes the next free row of a subset.
- `add` writes a row.
  - `tb.cloud.tdm.add("Contacts", {"LastName": "Doe", "Age": 41})`
  - A misspelled data set or column is created, not rejected. Check the names.
  - Tosca Cloud picks the column type then. `tx cloud tdm dataset get <set>` shows it.
  - The new row stays free. Give it a value unique to the run, such as a timestamp, and `find` it by that.
- Other languages use their own case: `nextRow` in JS and Java, `Find`, `NextRow` and `Add` in C#.
- Create the data set, columns and rows beforehand with the CLI.

## On the CLI
- It goes to Tosca Cloud over REST with the sign-in of `tx auth`.
- It never goes through TBox, so it runs on Linux and macOS and needs no host.
- Every answer is JSON with a `url` of the page that shows it.

### Data sets
- `tx cloud tdm dataset list`
- `tx cloud tdm dataset get <set>`
- `tx cloud tdm dataset add <name> --column LastName --column Age:number`
- `tx cloud tdm dataset modify <set> --add-column City --rename-column Old=New --retype-column Age=text --drop-column X --yes`
- `tx cloud tdm dataset delete <set> --yes`

### Rows
- `tx cloud tdm row list <set> [--where City=Vienna] [--free|--used] [--limit N]`
- `tx cloud tdm row add <set> LastName=Doe Age=41`
- `tx cloud tdm row update <set> <rowId> City=Graz`
- `tx cloud tdm row delete <set> <rowId>... --yes`
- `tx cloud tdm row reuse <set> <rowId>...` frees used rows. `--where` works too.

### Rules
- `row list` returns 20 rows by default. `more` says when there are more.
- `delete` and `--drop-column` without `--yes` change nothing and say what they would remove.
- A locked data set refuses writes.
- A number column takes numbers only. A boolean column takes `true` or `false`.
- `tx cloud tdm url [<set>]` prints the page URL. `tx cloud tdm open [<set>]` opens it.
- With no browser, give the user the `url`.

## Workspace
- `tx config get workspace`, `tx config workspaces` and `tx config set workspace <name>` read and set it.
- `tx auth --url <the browser's URL>` takes it from the URL.
- When TBox asks for a sign-in after about an hour, run `tx stop` and ask the user first. The next call starts fresh.
