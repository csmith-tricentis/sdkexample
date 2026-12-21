---
name: tbox-setup
description: "Sets up a machine or repository for Tricentis coded tests: signs tx in, installs the agent skills and keeps the test metadata file for Tosca Cloud in sync. Use when tx says to run `tx auth`, when the TBox runtime is missing, when a skill is stale, when asked to set up a project, to run `tx manifest`, or to show tests in Tosca Cloud or Tosca Commander."
metadata:
  version: "16"
---

# Setting up tx

Do these steps once per machine or repository.

## Sign in
- Run `tx auth` and sign in with a `<tenant>.my.tricentis.com` account.
- Without it, tx cannot download TBox, and every step fails.
- Run `tx status` to check that the host runs.
- In CI there is nobody to confirm the browser sign-in: sign in with a client, its secret from the CI's secrets. The tests take the agent client, the upload an API client:
  ```
  TX_AUTH_CLIENT_ID=E2G_Agents TX_AUTH_CLIENT_SECRET=$AGENT_SECRET tx auth
  pytest --junitxml=results.xml
  TX_AUTH_CLIENT_ID=Tricentis_Cloud_API TX_AUTH_CLIENT_SECRET=$API_SECRET tx cloud playlist upload results.xml
  ```

## Install the skills
- `tx skill install` writes them to `.claude/skills/` of the project (`--global` writes to `~/.claude/skills/`).
- For other coding agents, pass `--agent cursor` (or `grok`), `--agent copilot`, `--agent codex`, or `--agent all` (comma-separated or repeatable; combines with `--global`).
- Use `--out-dir PATH` for a custom skills folder (cannot be combined with `--agent`).
- Run it again after you upgrade tx.

## Keep the test index in sync
Tosca Cloud finds tests in `tricentis-automation-manifest.json`. Create it once, then keep it in sync:
```
tx manifest generate --project tests tests/smoke tests/integration
tx manifest sync
tx manifest check
```
- Run `sync` after every change to tests, and commit the file with the tests.
- Run `check` before a push. Exit 1 means run `sync`.
- Read [references/tosca-cloud-git.md](references/tosca-cloud-git.md) for docstrings, ids, tags and `paths`.

## Tosca Cloud and Tosca Commander
- Tests also run without them: `pytest`, `dotnet test`, `mvn test`, `npm test` or CI.
- Connecting a Git repository, the coded tests feature flag and the Commander add-in are admin steps. Tell the user. Do not try them yourself.
