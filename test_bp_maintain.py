"""Maintain Business Partner 17300001 as a supplier (script BP.xlsx), up to but NOT including Save (step 8).

Scenario: a user logs on to the SAP Fiori launchpad (system s42025, client 100) as user03, opens Maintain Business
Partner, finds business partner 17300001, opens it in the role Supplier (Fin.Accounting), switches to change mode,
enters the Interest Indicator (company code data) and reviews the accounting clerk data on the Correspondence tab.
The test then leaves the transaction with Exit and never saves, so the partner stays unchanged.

Credentials come from the environment, never from this file (run_billing.sh prompts for the password):
    ./run_billing.sh test_bp_maintain.py
"""
import os
import pathlib
import time

LAUNCHPAD = "https://s42025.tricentis.com:44301/sap/bc/ui5_ui5/ui2/ushell/shells/abap/FioriLaunchpad.html?sap-client=100&sap-language=EN"
APP = "Maintain Business Partner"
PARTNER = "17300001"
ROLE = "Supplier (Fin.Accounting)"
INTEREST_INDICATOR = "01"
HERE = pathlib.Path(__file__).parent
CC = {"CrossContextSearch": "True"}   # the SAP GUI for HTML screens sit in a nested context

TAB_BAR = "Supplier: Account Management*Supplier: Payment Transactions*Supplier: Correspondence*Vendor: Status*Supplier: Withholding Tax*Vendor: Texts*Vendor: Country-Spec. Enh. 2"
SEARCH_PARTNER = "M0:46:1:1:1:2B262:1:1::0:16"      # Bus. Partner field of the search
INTEREST = "M0:46:1:1:2:2:2:3B257:1:11::0:24"        # Interest Indicator (Account Management tab)
CLERK = "M0:46:1:1:2:2:2:3B259:1:2::0:24"            # Clerk Abbrev. (Correspondence tab)
CLERK_MAIL = "M0:46:1:1:2:2:2:3B259:1:2::5:24"       # Clrk's internet add. (Correspondence tab)


def guarded(tb, name, action):
    """Run one action; when it fails, save a scan of the screen so the selector can be fixed."""
    try:
        return action()
    except Exception:
        (HERE / f"scan_failed_{name}.txt").write_text(str(tb.scan()))
        raise


def test_maintain_business_partner_without_saving(tb):
    with tb.group("Log on to the SAP Fiori launchpad as user03"):
        tb.open(LAUNCHPAD)
        page = tb.web.page()
        page.textbox(id="USERNAME_FIELD-inner").input(os.environ["FIORI_USER"])
        page.textbox(id="PASSWORD_FIELD-inner").input(os.environ["FIORI_PASSWORD"])
        page.button(id="LOGIN_LINK").click()
        guarded(tb, "bp_launchpad", lambda: page.textbox(id="searchFieldInShell-input-inner", steering=CC).verify("True", prop="Visible", timeout=45000))
        time.sleep(5)  # give the browser time to finish logging in

    with tb.group("Open the app Maintain Business Partner: the Maintain Business Partner view is displayed"):
        page = tb.web.page()
        search = page.textbox(id="searchFieldInShell-input-inner", steering=CC)
        try:
            search.verify("True", prop="Visible", timeout=0)   # already open? then do not open it again
        except Exception:
            guarded(tb, "bp_open_search", lambda: page.button(params={"ApiType": "sap.esh.search.ui.controls.SearchButton"}, id="searchFieldInShell-button", steering=CC).click())
        guarded(tb, "bp_search", lambda: search.input(APP, then="ENTER"))
        # two tiles carry this name and their ids change per session: click the first one found by its title text
        time.sleep(8)  # wait for the search results (two tiles match, so a verify on the tile would be ambiguous)
        page.javascript(
            "const t = [...document.querySelectorAll('[id^=__tile][id$=-title]')]"
            f".find(e => e.innerText.trim() === '{APP}'); "
            "document.getElementById(t.id.replace('-title', '')).click(); return ''")
        page = tb.web.page()
        guarded(tb, "bp_view", lambda: page.textbox(id=SEARCH_PARTNER, steering=CC).verify("True", prop="Visible", timeout=45000))

    with tb.group(f"Select partner {PARTNER}: the partner is displayed in the lower part of the view"):
        guarded(tb, "bp_find", lambda: (
            page.textbox(id=SEARCH_PARTNER, steering=CC).input(PARTNER),
            page.button(inner_text="Start", tag="DIV", steering=CC).click()))
        results = page.table(id="C105", steering=CC)
        guarded(tb, "bp_found", lambda: results.row(index=1).cell(index=1).verify(PARTNER))

    with tb.group(f"Open partner {PARTNER}: Display Organization {PARTNER} is displayed"):
        # a double-click on the number cell opens a 'Details' pop-up; the description cell opens the partner
        guarded(tb, "bp_open", lambda: results.row(index=1).cell(index=2).double_click())
        page = tb.web.page()
        role = page.combobox(params={"Title": "BP Role for Screen Usage", "Tag": "INPUT"}, steering=CC)
        guarded(tb, "bp_display_screen", lambda: role.verify("True", prop="Visible", timeout=45000))

    with tb.group(f"Change the BP role: Display Organization {PARTNER}, role {ROLE} is displayed"):
        guarded(tb, "bp_role", lambda: role.select([ROLE]))
        guarded(tb, "bp_role_check", lambda: role.verify(ROLE))

    with tb.group("Switch between display and change: the business partner master data can be edited"):
        guarded(tb, "bp_change", lambda: page.button(inner_text="Switch Between Display and Change", tag="DIV", steering=CC).click())
        guarded(tb, "bp_change_check", lambda: page.element(id="shellAppTitle", steering=CC).verify("Change Organization*"))

    with tb.group(f"Company code data: the interest indicator is set to {INTEREST_INDICATOR}"):
        guarded(tb, "bp_company_code", lambda: page.button(inner_text="Company Code", tag="DIV", steering=CC).click())
        guarded(tb, "bp_interest_enter", lambda: page.textbox(id=INTEREST, steering=CC).input(INTEREST_INDICATOR))
        guarded(tb, "bp_interest", lambda: page.textbox(id=INTEREST, steering=CC).verify(INTEREST_INDICATOR))

    with tb.group("Correspondence: the accounting clerk data is shown"):
        tabs = page.combobox(params={"OuterText": TAB_BAR, "Tag": "TD"}, steering=CC)
        guarded(tb, "bp_tab_correspondence", lambda: tabs.select(["Supplier: Correspondence"]))
        guarded(tb, "bp_clerk", lambda: page.textbox(id=CLERK, steering=CC).verify("*"))
        guarded(tb, "bp_clerk_mail", lambda: page.textbox(id=CLERK_MAIL, steering=CC).verify("*@*"))

    # Step 8 (Save) is deliberately not performed. Leave the transaction without saving.
    with tb.group("Exit the transaction without saving: the business partner stays unchanged"):
        guarded(tb, "bp_exit", lambda: page.button(inner_text="Exit", tag="DIV", steering=CC).click())
