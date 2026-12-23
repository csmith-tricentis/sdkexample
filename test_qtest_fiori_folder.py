"""One test per test case in qTest folder 14495987 (project 251591 "Tricentis One Testing").

https://eliteeu.qtestnet.com/p/251591/portal/project#id=14495987&object=0&tab=testdesign

Each test is named by its qTest ID (TC-853 -> test_TC_853); the first docstring line is the name Tosca Cloud shows.

The folder holds assessment scorecards ("Generate: ..."). The Fiori scenario behind each one is a manual case in the
same qTest project, and its steps are scripted here:

    TC-853  Reset Cleared Items                  <- manual TC-51  (Fiori app Reset Cleared Items)
    TC-912  Clear G/L Accounts                   <- manual TC-44  (Fiori app Clear G/L Accounts)
    TC-872  Edit Options for Journal Entries     <- manual TC-45  (Fiori profile settings, default values)
    TC-839  Display Line Item Entry              <- source TC-392 is not in this project: skeleton, skips
    TC-862  Post General Journal Entries         <- source TC-394 is not in this project: skeleton, skips

Safe by default:
* Credentials come from the environment (FIORI_USER, FIORI_PASSWORD); without them the test skips.
* TC-853, TC-912 and TC-872 change SAP data. Each stops (skips) before its first write unless ALLOW_SAP_POSTING=1.
* The locators are written from the manual step text. They have not been checked against a scan of this system yet:
  scan each screen once (tx run 'scan()') and correct the names the first run reports.
"""
import datetime
import os
from pathlib import Path

import pytest
from tricentis_automation import Secret
from tricentis_automation.fiori import Fiori

LAUNCHPAD = "https://s42025.tricentis.com:44301/sap/bc/ui5_ui5/ui2/ushell/shells/abap/FioriLaunchpad.html?sap-client=100&sap-language=EN"
TODAY = datetime.date.today()
CURRENT_YEAR = str(TODAY.year)
FIRST_OF_MONTH = TODAY.replace(day=1).strftime("%m/%d/%Y")  # this user's date format is MM/DD/YYYY (Settings, Language and Region)

# TC-912 test data, mapped to this system (the manual case's 0001 / 790100 / YKON does not exist on s42025):
# company code 1710 has open items on 17 accounts; 12531000 has a single open item. Confirm before enabling postings.
CLEARING_COMPANY_CODE = "1710"
CLEARING_GL_ACCOUNT = "12531000"
REVERSAL_REASON = "Wrong posting"  # TC-853: the reasons this system offers (the manual case's 'P1 MANUAL DATA ENTRY ERROR' is not one)


def _load_env():
    """Read KEY=VALUE lines from .env (next to this file, else one folder up) into os.environ, without overriding."""
    for folder in (Path(__file__).parent, Path(__file__).parent.parent):
        env_file = folder / ".env"
        if env_file.is_file():
            for line in env_file.read_text(encoding="utf-8-sig").splitlines():
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
            return


_load_env()  # at import time, so the TBox host started later inherits the values (Secret.from_env reads them there)


def _login(tb):
    """Open the launchpad and sign in with the test user from the environment (or the .env file)."""
    if not (os.environ.get("FIORI_USER") and os.environ.get("FIORI_PASSWORD")):
        pytest.skip("FIORI_USER and FIORI_PASSWORD are not set")
    f = Fiori(tb)
    # Secret.of, not Secret.from_env: the TBox host is already running and does not see values loaded from .env
    f.login(LAUNCHPAD, os.environ["FIORI_USER"], Secret.of("FIORI_PASSWORD", os.environ["FIORI_PASSWORD"]))
    return f


def _allow_write(what):
    """Stop before a step that changes SAP data, unless the run is explicitly allowed to."""
    if os.environ.get("ALLOW_SAP_POSTING") != "1":
        pytest.skip(f"Stopped before a step that changes SAP data ({what}). Set ALLOW_SAP_POSTING=1 to allow it.")


def _sign_out(f):
    f.action("Profile").click()
    f.action("Sign Out").click()


def _skeleton(reason):
    pytest.skip(f"Assessment scorecard, not an application test: {reason}")


@pytest.mark.tricentis_automation(id="tc-853")
def test_TC_853(tb):
    """TC-853

    Generate: Reset Cleared Items. Scripts manual test TC-51 (reference TC_TR_GPT_Fiori_Reset_Cleared_Items).
    Changes data: resets a cleared document and posts a reversal.
    qTest: https://eliteeu.qtestnet.com/p/251591/portal/project#tab=testdesign&object=1&id=54598679"""
    with tb.group("Open the Fiori launchpad and log in with the test user"):
        f = _login(tb)
        f.page_title()  # the launchpad home page is shown

    with tb.group("Search for the app 'Reset Cleared Items' and open it"):
        # this launchpad has no shell search; the app sits in the App Finder catalog 'General Ledger - Journal Entry Clearing'
        f.open_app("ClearingAccountingDocument-resetClearedItems", fresh=True)
        f.wait_ready()

    with tb.group("Enter Company Code 1710, Fiscal Year of Clearing Journal Entry and Posting Date, then Go"):
        f.field("Company Code").set("1710")
        f.field("Fiscal Year of Clearing Journal Entry").set(CURRENT_YEAR)
        f.field("Posting Date").set(FIRST_OF_MONTH)
        f.go()
        items = f.growing_table("Clearing Entries")  # if this is a grid, not a growing table, use f.virtual_grid
        assert items.count() >= 1, "a list of cleared items with at least one line item"

    with tb.group("Select the first line item in the list"):
        items.open(1)  # no row selection in this list: the entry's page has the Reset and Reset and Reverse buttons
        f.wait_ready()
        assert f.action("Reset and Reverse").is_enabled()

    with tb.group("Choose 'Reset and Reverse'"):
        f.action("Reset and Reverse").click()
        dialog = f.dialog("Reverse Journal Entry")  # a dialog opens in which a reversal reason is chosen

    with tb.group("Select the Reversal Reason and choose Reverse Journal Entry"):
        # the manual case names 'P1 MANUAL DATA ENTRY ERROR'; this system offers 'Wrong posting' (the dialog's default)
        dialog.field("Reversal Reason").set(REVERSAL_REASON)
        _allow_write("resets a cleared document and posts a reversal")
        dialog.action("Reverse Journal Entry").click()

    with tb.group("Read the success message and choose OK"):
        message = f.dialog("Success").read()
        assert "was posted in company code 1710" in message, message
        f.dialog("Success").action("OK").click()

    with tb.group("Sign out of the launchpad and close the browser"):
        _sign_out(f)


@pytest.mark.tricentis_automation(id="tc-912")
def test_TC_912(tb):
    """TC-912

    Generate: Clear G/L Accounts. Scripts manual test TC-44 (reference RET_FI_Fiori_Clear_GL_Account, unreliable).
    Changes data: posts a journal entry, then clears the open items with a second posting.
    qTest: https://eliteeu.qtestnet.com/p/251591/portal/project#tab=testdesign&object=1&id=54598738"""
    with tb.group("Open the Fiori launchpad and log in with the test user"):
        f = _login(tb)

    with tb.group("Enter G/L Account and Company Code details, then Go"):
        f.open_app("AccountingDocument-manageManualclearing", fresh=True)  # tile 'Clear G/L Accounts' (Manual Clearing)
        f.field("Company Code").set(CLEARING_COMPANY_CODE)  # first: SDK 1.0 only accepts a G/L account the app suggests for this company code
        f.field("G/L Account").set(CLEARING_GL_ACCOUNT)
        f.go()

    with tb.group("Click on the right arrow of the first content row"):
        accounts = f.virtual_grid("Accounts")
        accounts.open(1)

    with tb.group("Navigate to Post to G/L Account"):
        f.section("Post to G/L Account").open()

    with tb.group("Wait until Line Items are enabled"):
        f.wait_ready()  # the line items are a list of rows: fields are "1.<label>", "2.<label>" once there are two rows

    with tb.group("Enter first line item: G/L account and company code from the test data, debit 100"):
        # the manual step also sets Financial Transaction Type 100: this system has no such field
        f.field("1.G/L Account").set(CLEARING_GL_ACCOUNT)
        f.field("1.Debit Amount (USD)").set("100")
        f.action("1.Add").click()  # adds row 2 (a second "Add" exists on the page, hence the prefix)

    with tb.group("Enter second line item: G/L account and company code from the test data, credit 100"):
        f.field("2.G/L Account").set(CLEARING_GL_ACCOUNT)
        f.field("2.Credit Amount (USD)").set("100")

    with tb.group("Wait for the second item to get its line item completed"):
        f.wait_ready()  # the balance label reads 'Balance: 0.00' when the two lines are balanced

    with tb.group("Click on Post"):
        _allow_write("posts a journal entry on the test G/L account")
        f.action("Post").click()

    with tb.group("Verify Journal Entry Posted, then Go Back to Worklist"):
        posted = f.toast() or " ".join(f.messages())
        assert posted.startswith("Journal entry"), posted
        journal_entry = "".join(c for c in posted.split("(")[0] + posted if c.isdigit())[:10]  # number shown in the message
        f.action("Go Back to Worklist").click()

    with tb.group("Click on the right arrow of the first content row"):
        f.growing_table("Items").open(1)

    with tb.group("Right-click Journal Entry, then Go to Table Settings"):
        f.action("Journal Entry").right_click()
        f.action("Go to Table Settings").click()

    with tb.group("Navigate to the Filter tab"):
        f.section("Filter").open()

    with tb.group("Enter the Journal Entry posted above and choose OK"):
        f.field("Journal Entry").set(journal_entry)
        f.action("OK").click()

    with tb.group("Clear the G/L items"):
        f.action("Clear").click()

    with tb.group("Click on Post"):
        _allow_write("posts the clearing document")
        f.action("Post").click()

    with tb.group("Verify Journal Entry Posted, then Go Back to Worklist"):
        posted = f.toast() or " ".join(f.messages())
        assert posted.startswith("Journal entry"), posted
        f.action("Go Back to Worklist").click()

    with tb.group("Sign out of the launchpad and close the browser"):
        _sign_out(f)


@pytest.mark.tricentis_automation(id="tc-872")
def test_TC_872(tb):
    """TC-872

    Generate: Edit Options for Journal Entries. Scripts manual test TC-45
    (reference RET_FI_GL_Fiori_Edit_Options_for_Journal_Entries, cannot run).
    Changes data: saves the user's default Company Code, then puts the previous one back.
    qTest: https://eliteeu.qtestnet.com/p/251591/portal/project#tab=testdesign&object=1&id=54598698"""
    with tb.group("Open the Fiori launchpad and log in with the test user"):
        f = _login(tb)

    with tb.group("Click on Profile"):
        f.action("Profile").click()

    with tb.group("Navigate to Profile Settings: Settings, Default Values"):
        f.action("Settings").click()
        f.action("Default Values").click()  # a list entry in the Settings dialog, so an action, not a section

    with tb.group("Enter Company Code 0001 and Save"):
        previous = f.field("Company Code").read()
        f.field("Company Code").set("0001")
        _allow_write("saves the user's default values")
        f.action("Save").click()

    with tb.group("Restore default settings"):
        # this system has no 'Restore Default' button: put the company code back that the user had before
        if not previous.startswith("0001"):
            f.field("Company Code").set(previous.split(" ")[0])
            f.action("Save").click()

    with tb.group("Open Post General Journal Entries (the options of the manual test are not in this system's UI)"):
        # 'Set Document Date' and 'Functional Currency' do not exist here; the app only shows their effect
        f.open_app("AccountingDocument-postGLDocument", fresh=True)

    with tb.group("Verify Posting Date and Transaction Currency"):
        assert f.field("Company Code").read().startswith("0001"), "the saved default Company Code is used"
        assert f.field("Transaction Currency").read().startswith("EUR")
        assert f.field("Posting Date").read(), "the Posting Date is filled"

    with tb.group("Sign out of the launchpad and close the browser"):
        _sign_out(f)


@pytest.mark.tricentis_automation(id="tc-839")
def test_TC_839(tb):
    """TC-839

    Generate: Display Line Item Entry (change item text, open Journal Entry Analyzer).
    Source manual test TC-392 (reference TC_TR_GPT_Fiori_Display_Line_Items_Entry, passes) is not in this project.
    Nothing to script until its steps are available.
    qTest: https://eliteeu.qtestnet.com/p/251591/portal/project#tab=testdesign&object=1&id=54598665"""
    with tb.group("Display a line item entry, change the item text and open the Journal Entry Analyzer"):
        _skeleton("the steps of TC-392 are not in this qTest project")


@pytest.mark.tricentis_automation(id="tc-862")
def test_TC_862(tb):
    """TC-862

    Generate: Post General Journal Entries (simulate and post a balanced entry).
    Source manual test TC-394 (reference ZW_FI_GL_R2R_Fiori_Post_General_Journal_Entries, passes) is not in this project.
    Nothing to script until its steps are available.
    qTest: https://eliteeu.qtestnet.com/p/251591/portal/project#tab=testdesign&object=1&id=54598688"""
    with tb.group("Simulate and post a balanced general journal entry"):
        _skeleton("the steps of TC-394 are not in this qTest project")
