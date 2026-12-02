"""Validate Billing Output Email -- built from 'claude Example.xlsx'.

Step 1: Using the Search feature, look for Display Billing Documents
Step 2: Once found, select the entry to go into the screen
Step 3: Enter the Billing Document #90000035 and hit enter

Credentials come from the environment (run_billing.sh prompts for them):
  FIORI_USER, FIORI_PASSWORD
On a failing step the screen is saved to scan_failed_<step>.txt so selectors can be fixed.
"""
import os
import pathlib

URL = "https://s42025.tricentis.com:44301/sap/bc/ui5_ui5/ui2/ushell/shells/abap/FioriLaunchpad.html"
APP = "Display Billing Documents"
BILLING_DOC = "90000035"
CC = {"CrossContextSearch": "True"}  # the launchpad shell lives in a nested context
HERE = pathlib.Path(__file__).parent


def step(tb, name, action):
    try:
        return action()
    except Exception:
        (HERE / f"scan_failed_{name}.txt").write_text(str(tb.scan()))
        raise


def test_display_billing_document_via_search(tb):
    tb.open(URL)
    page = tb.web.page()

    # Login
    page.textbox(id="USERNAME_FIELD-inner").input(os.environ["FIORI_USER"])
    page.textbox(id="PASSWORD_FIELD-inner").input(os.environ["FIORI_PASSWORD"])
    page.button(id="LOGIN_LINK").click()

    # Step 1: Search for Display Billing Documents. In a live session the search field was already open,
    # so only open it when it is not visible (the Visible property reads "True", capital T).
    search = page.textbox(id="searchFieldInShell-input-inner", steering=CC)
    try:
        search.verify("True", prop="Visible", timeout=0)
    except Exception:
        step(tb, "open_search", lambda: page.button(id="searchFieldInShell-button", steering=CC).click())
    step(tb, "search_visible", lambda: search.verify("True", prop="Visible"))
    step(tb, "search_text", lambda: search.input(APP, then="ENTER"))

    # Step 2: select the exact entry (not "... from Archive" / "Preliminary ...")
    step(tb, "select_entry", lambda: page.button(params={"Header": APP, "ApiType": "sap.m.GenericTile"}, steering=CC).click())

    # Step 3: enter the billing document number and hit enter (SAP GUI for HTML screen)
    step(tb, "billing_doc", lambda: page.textbox(id="M0:46:::2:17", steering=CC).input(BILLING_DOC, then="ENTER"))

    # Result: the invoice opens ("Invoice 90000035 (F2) Display: Overview of Billing Items")
    step(tb, "document_opened", lambda: page.textbox(id="M0:46:::0:21", steering=CC).verify(BILLING_DOC))
    (HERE / "scan_billing_doc.txt").write_text(str(tb.scan()))
