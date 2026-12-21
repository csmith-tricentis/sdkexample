# Coded tests in Git for Tosca Cloud

Read this when you write pytest tests that Tosca Cloud should show and run from Git, and when `tx manifest` reports an error. For a pytest run's results that should show in Tosca Cloud, read the last section.

## How it works
- Tosca Cloud runs pytest tests straight from Git.
- It finds them in one file, `tricentis-automation-manifest.json`, which tx writes.
- A test that is not in that file does not exist for Tosca Cloud.
- Commander's Coded Test add-in shows the same tests.

## Steps
1. Once: `tx manifest generate --project tests tests/smoke tests/integration`.
2. After every change to tests: `tx manifest sync`. Commit the file with the tests.
3. Before a push: `tx manifest check`. Exit 1 means run `sync`.

- The file goes into the `--project` folder.
- Put the suite's `requirements.txt` and `pytest.ini` in that folder too.
- All paths must be in one Git repository, with no submodules.

## What Tosca Cloud shows
### Name and description
- They come from the docstring. Write every test like this:

```python
def test_voucher(tb):
    """Checkout with voucher

    Buys one item with a 10% voucher and checks that the total drops by 10%."""
```

### Path
- The path is the folder the user sees the test in.
- By default it is the test file's folder.
- To group differently, give a path a prefix:

```
tx manifest generate --project tests tests/smoke --prefix smoketests tests/integration --prefix integrationtests
```

### Tags
- A tag is a pytest marker. `@pytest.mark.smoke` is the tag `smoke`.
- `--tag mobile` after a path adds a tag to all its tests.
- Playlists pick tests by tag. Tag by what a run needs: `smoke`, `regression`, `windows`, `mobile`.

### Steps
- A step is a call to a project function. `open_shop(tb)` is "Open shop".
- A step is also a `with tb.group("Pay"):` block.
- A test that only calls `tb` directly has no steps until it runs.
- Write tests as calls to functions named after what a user does, or as `tb.group` blocks.

### Id
- The id is the pytest node id: `smoke/test_cart.py::test_voucher`.
- Renaming or moving the test changes the id.
- Tosca Cloud then sees a new test and loses its history and playlist rows.
- Pin the id of a test in a playlist: `@pytest.mark.tricentis_automation(id="checkout-with-voucher")`.
- Use lowercase and never change it.

## Editing the file
- You may edit the `"paths"` block, then run `tx manifest sync`:

```json
"paths": [
  { "path": "smoke", "tags": ["smoke"], "prefix": "smoketests" },
  "integration"
]
```

- Never edit the `"tests"` block. `sync` writes it again.
- To change one test, change its docstring or add `@pytest.mark.tricentis_automation(...)`.
- Its options are `id=`, `tags=[...]`, `path="Shop/Cart"` and `exclude=True`.
- Use string literals only.

## Errors
- `file:line: error <code>: ...` means nothing was written. Fix the line it names.
- A warning (`no-docstring`, `no-business-steps`) changes nothing in the file. Fix it anyway: the user reads it in Tosca Cloud.

## Upload a pytest run (`tx cloud playlist upload`)

- `tx cloud playlist upload <junit.xml>` turns the run into a run of Tosca Cloud, shaped as an E2G agent run of the same tests. With the test manifest (`tricentis-automation-manifest.json` in `--root`, or `--manifest <file>`) each entry that ran is one test case, named and in the folder the entry gives, with the JUnit of all its tests (every parameter set), their test steps and the screenshots those steps name: a manifest of 13 tests gives 13 test results. Without a manifest each test file is a test case, in folders for its directories. It goes to Tosca Cloud over REST, never through TBox, so it needs no host and runs on every platform. The run is not linked to a Git connection or a playlist. It prints `runInfoId` and `url`, the run's page (`--json` for one JSON object); warnings go to stderr. `tx help playlist` lists it all.
- A test that ran but is not in the manifest (excluded, or added since `tx manifest sync`) is left out with a warning naming it: run `tx manifest check`, and `tx manifest sync` when it says the manifest is stale. An entry that did not run is not uploaded.
- Run pytest with `--junitxml=<file>`, from pytest's rootdir, or pass `--root <rootdir>`: the JUnit names each test by its file's path from there. `-o junit_family=xunit1` also names the file, which tx uses only when the classname does not find it (an inherited test's `file` is its base class's file). A collection error (a broken conftest or package) becomes a test case of its own.
- The steps come from one run folder of the steps root per test process. Name them with `--steps <folder>` (again for each), or set `TX_STEPS_RUN=<name>` for both pytest and tx so pytest writes into that run folder and tx reads it. Without either, tx takes the steps root's only run folder, leaves it out when it is older than the run, and stops with an error when there are several. When `TX_STEPS_RUN` names a folder that is not there (no test wrote steps), the JUnit goes alone. `--no-steps` uploads the JUnit only.
- A steps file goes to the test case of the test its `nodeId` names (pytest's node id, which the SDK writes on the root step). A steps file of an older SDK, or of a `TBox.begin_test` session, has no `nodeId` and goes by its test's name (`test_x[param]`): when several test cases share it, its steps stay out, with a warning.
- It asks for the scope `tta`, which Playlist takes. A client given to the upload (`TX_AUTH_CLIENT_ID` or `--client-id`, its secret in `TX_AUTH_CLIENT_SECRET`, with `Tosca_CloudTenant`, `Tosca_CloudEnvironment` outside prod and `Tosca_CloudWorkspaceId`) gets a token for that upload alone; the sign-in of `tx auth` stays. Else a token in `TX_AUTH_TOKEN`, else the sign-in of `tx auth`: on the user's machine its device sign-in uploads (one from before tx asked for `tta` is refused with 401 or 403: run `tx auth` again), and after a client sign-in tx asks that client for `tta`. The agent client `E2G_Agents`, which runs the tests, is not allowed `tta`: pass the upload an API client such as `Tricentis_Cloud_API`. On a Trident tenant use a client too. The client or user needs PlaylistRun Write in the workspace.
- In CI (with `TX_STEPS_RUN` set for pytest and the upload when the tests write steps):

  ```text
  TX_AUTH_CLIENT_ID=E2G_Agents TX_AUTH_CLIENT_SECRET=$AGENT_SECRET tx auth
  pytest --junitxml=results.xml
  TX_AUTH_CLIENT_ID=Tricentis_Cloud_API TX_AUTH_CLIENT_SECRET=$API_SECRET tx cloud playlist upload results.xml
  ```

- `--dry-run` shows the test cases and files it would send, with no sign-in. `--name` names the run (default: the suite's name and the time).
