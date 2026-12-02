"""Validate Billing Output Email (from 'claude Example.xlsx').

Credentials come from the environment, never from this file:
  export FIORI_USER=...   export FIORI_PASSWORD=...
(run_billing.sh prompts for the password.)
"""
import os
import pathlib

URL = "https://s42025.tricentis.com:44301/sap/bc/ui5_ui5/ui2/ushell/shells/abap/FioriLaunchpad.html"
APP = "Display Billing Documents"
BILLING_DOC = "9000001"
HERE = pathlib.Path(__file__).parent


def dump(tb, name):
    """Save a scan of the current screen so selectors can be corrected."""
    (HERE / f"{name}.txt").write_text(str(tb.scan()))


def step(tb, name, action):
    try:
        return action()
    except Exception:
        dump(tb, f"scan_failed_{name}")
        raise


def test_validate_billing_output_email(tb):
    tb.open(URL)
    page = tb.web.page()

    # Login
    page.textbox(id="USERNAME_FIELD-inner").input(os.environ["FIORI_USER"])
    page.textbox(id="PASSWORD_FIELD-inner").input(os.environ["FIORI_PASSWORD"])
    page.button(id="LOGIN_LINK").click()

    # Step 1: use the Search feature (field is already in the shell header; scope "Apps")
    CC = {"CrossContextSearch": "True"}
    search = page.textbox(id="searchFieldInShell-input-inner", steering=CC)
    try:
        search.verify(True, prop="Visible", timeout=0)  # already open? then don't open it again
    except Exception:
        step(tb, "open_search", lambda: page.button(id="searchFieldInShell-button", steering=CC).click())
    step(tb, "search_visible", lambda: search.verify(True, prop="Visible"))
    step(tb, "search_text", lambda: search.input(APP, then="ENTER"))

    # Step 2: once found, select the entry to go into the screen
    step(tb, "select_result", lambda: page.element(text=APP + "*", steering=CC).click())

    # Step 3: enter the billing document number and press Enter
    step(tb, "billing_doc", lambda: page.textbox(id="*billingdocument*", steering=CC).input(BILLING_DOC, then="ENTER"))

    dump(tb, "scan_billing_doc")
