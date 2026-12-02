#!/usr/bin/env bash
# Runs the billing email test: activates the venv, prompts for the Fiori password (not stored).
cd "$(dirname "$0")" || exit 1
source .venv/bin/activate
export FIORI_USER="${FIORI_USER:-user03}"
if [ -z "$FIORI_PASSWORD" ]; then
  read -rs -p "Fiori password for $FIORI_USER: " FIORI_PASSWORD; echo
  export FIORI_PASSWORD
fi
TBOX_HEADLESS=0 pytest -s "${1:-test_billing_search.py}"
