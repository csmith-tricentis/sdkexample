#!/usr/bin/env bash
# Runs a test (default: billing search) and writes a JUnit report to results/ on every run: activates the venv, prompts for the Fiori password (not stored).
cd "$(dirname "$0")" || exit 1
source .venv/bin/activate
export FIORI_USER="${FIORI_USER:-user03}"
if [ -z "$FIORI_PASSWORD" ]; then
  read -rs -p "Fiori password for $FIORI_USER: " FIORI_PASSWORD; echo
  export FIORI_PASSWORD
fi
TEST="${1:-test_billing_search.py}"
mkdir -p results
REPORT="results/$(basename "$TEST" .py)_$(date +%Y%m%d_%H%M%S).xml"
TBOX_HEADLESS=0 pytest -s "$TEST" --junitxml="$REPORT"
STATUS=$?
cp "$REPORT" "results/$(basename "$TEST" .py)_latest.xml"
echo "Report: $REPORT"

# Publish the latest report to GitHub after every run (set PUBLISH_RESULTS=0 to skip). Never blocks or prompts.
if [ "${PUBLISH_RESULTS:-1}" = "1" ]; then
  LATEST="results/$(basename "$TEST" .py)_latest.xml"
  git add -f "$LATEST" \
    && git -c user.name="${GIT_AUTHOR_NAME:-$(git config user.name || echo ch.smith)}" \
           -c user.email="${GIT_AUTHOR_EMAIL:-$(git config user.email || echo ch.smith@tricentis.com)}" \
           commit -q -m "Test results: $(basename "$TEST" .py) (exit $STATUS)" -- "$LATEST" \
    && GIT_TERMINAL_PROMPT=0 git push -q origin HEAD 2>&1 \
    && echo "Results pushed to GitHub." \
    || echo "Results not pushed (nothing new, or git sign-in needed): run 'git push' yourself."
fi
exit $STATUS
