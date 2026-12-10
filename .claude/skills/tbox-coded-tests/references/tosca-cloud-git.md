# Tosca Cloud: coded tests in Git (the manifest)

Read this before you write pytest tests that Tosca Cloud should show and run from Git, and when `tx manifest` reports an error.

## Coded tests in Git for Tosca Cloud

Tosca Cloud runs pytest tests straight from Git. It finds them in one file, `tricentis-automation-manifest.json`, which tx writes. What is not in that file does not exist for Tosca Cloud. Commander's Coded Test add-in shows the same tests.

Do this:

1. Once: `tx manifest generate --root tests tests/smoke tests/integration` (your test folders after `--root`). The file goes into the `--root` folder; Tosca Cloud runs the suite from there, so the suite's `requirements.txt` and `pytest.ini` belong in it too.
2. After every change to tests: `tx manifest sync`. Commit the file in the same commit as the tests.
3. Before a push: `tx manifest check` (exit 1: run `tx manifest sync`).

What Tosca Cloud shows for each test:

- **Name and description** come from the docstring. Write every test so:

  ```python
  def test_voucher(tb):
      """Checkout with voucher

      Buys one item with a 10% voucher and checks that the total drops by 10%."""
  ```

- **Path** is the folder the user sees the test in. By default it is the test file's folder (`smoke/shop/test_cart.py` shows under `smoke/shop`). When another grouping reads better, such as `smoketests` and `integrationtests`, give each path a prefix: `tx manifest generate --root tests tests/smoke --prefix smoketests tests/integration --prefix integrationtests`, or edit the prefix in the file (below).
- **Tags** are the test's pytest markers (`@pytest.mark.smoke` is the tag `smoke`). `--tag mobile` after a path adds a tag to all of its tests. Playlists pick tests by tag, so tag by what a run needs: `smoke`, `regression`, `windows`, `mobile`.
- **Steps** are the test's calls to project functions (`open_shop(tb)` is "Open shop") and its `with tb.step("Pay"):` blocks. A test that only calls `tb` directly has no steps until it runs, so write tests as calls to functions named after what a user does, or as `tb.step` blocks.
- **Id** is the pytest node id (`smoke/test_cart.py::test_voucher`). Renaming or moving the test changes it, and Tosca Cloud then sees a new test (its history and playlist rows are lost). For a test in a playlist, pin it: `@pytest.mark.tricentis_automation(id="checkout-with-voucher")`, lowercase, never changed.

You may edit the file's `"paths"` block yourself, then run `tx manifest sync`:

```json
"paths": [
  { "path": "smoke", "tags": ["smoke"], "prefix": "smoketests" },
  "integration"
]
```

Never edit the `"tests"` block: `sync` writes it again from the tests. To change one test, change its docstring or put `@pytest.mark.tricentis_automation(...)` on it: `id=`, `tags=[...]`, `path="Shop/Cart"` (its folder, instead of the default), `exclude=True` (leave it out). String literals only.

If `tx manifest` prints `file:line: error <code>: ...`, it wrote nothing: fix the line it names. A warning (`no-docstring`, `no-business-steps`) changes nothing in the file, but fix it: it is what the user reads in Tosca Cloud. All paths must be in one Git repository (no submodules).
