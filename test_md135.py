"""qTest module MD-135 (project Tricentis One Testing, module id 14495986), run through the Tricentis Automation SDK.

MD-135 holds "Generate:" assessment cases. Each one names a manual source test case; this file automates the
manual source tests that can run on this system (all display-only, nothing is posted or saved):

  test_tc825_display_document_flow          <- TC-52  Display Document Flow (G/L journal entry as T-accounts)
  test_tc841_general_ledger_overview        <- TC-39  General Ledger Overview (dashboard for company code 1710)
  test_tc861_automatic_account_determination <- TC-43  Automatic Account Determination (tax accounts)
  test_tc826_display_line_items_in_gl       <- TC-391 Display Line Items in General Ledger (project 225342; steps
                                               written from its title and description, the case is not readable)
  test_tc851_balance_sheet_income_statement <- TC-393 Balance Sheet/Income Statement (same; statement version 1799)

Not automated: TC-890 / TC-905 (Monitor Payments, sources TC-48 / TC-50) - reference script status "Cannot run",
Phase 1 scope "Out", and the app is not on this launchpad.

Log-in: with TBOX_SHARED=1 and TX_SESSION=<name> the tests run in a browser you already signed in to. Otherwise they
log in with FIORI_USER / FIORI_PASSWORD from the environment (never stored in this file).
The manual tests' last step (sign out and close the browser) is left to the session: signing out would end a shared one.
"""
import datetime
import os

from tricentis_automation import TBoxError
from tricentis_automation.fiori import Fiori

LAUNCHPAD = "https://s42025.tricentis.com:44301/sap/bc/ui5_ui5/ui2/ushell/shells/abap/FioriLaunchpad.html?sap-client=100&sap-language=EN"
CC = {"CrossContextSearch": "True"}
COMPANY_CODE = "1710"


def open_launchpad(tb):
    """Step 1 of every source test: the launchpad home page is shown, logged in with the test user."""
    tb.open(LAUNCHPAD, fresh=True)
    page = tb.web.page()
    if page.textbox(id="USERNAME_FIELD-inner").count() > 0:
        page.textbox(id="USERNAME_FIELD-inner").input(os.environ["FIORI_USER"])
        page.textbox(id="PASSWORD_FIELD-inner").input(os.environ["FIORI_PASSWORD"])
        page.button(id="LOGIN_LINK").click()
        page = tb.web.page()
    page.button(title="Open Search", tag="BUTTON", visible=True, steering=CC).verify("True", prop="Visible", timeout=45000)
    return page


def open_app(tb, page, header):
    """Search the launchpad for an app and open its tile."""
    page.button(title="Open Search", tag="BUTTON", visible=True, steering=CC).click()
    page.textbox(type="search", id="searchFieldInShell-input-inner", tag="INPUT", visible=True,
                 steering={"FireEvent": "input;change"}).input(header, then="ENTER")
    page.button(params={"Header": header, "Subheader": "", "ApiType": "sap.m.GenericTile"}, visible=True).click()
    return tb.web.page()


def fill(tb, f, name, key, value):
    """Set a smart filter bar value. The field then shows it with its description, e.g. '1710 (Company Code 1710)',
    which set()'s exact check rejects; in that case verify that the input's value contains what was entered."""
    try:
        f.field(name).set(value)
    except TBoxError as e:
        if "VerifyFailed" not in str(e):
            raise
        tb.web.page().textbox(css=f'input[id$="filterItemControl_BASIC-{key}-inner"]', visible=True).verify(
            f"*{value}*", prop="Value")


def test_tc825_display_document_flow(tb):
    """TC-52: find journal entry 100000005 (company code 1710, fiscal year 2023), show its G/L document flow,
    display it as T-accounts and check the journal entries and their ledgers."""
    f = Fiori(tb)
    with tb.group("Open the launchpad"):
        page = open_launchpad(tb)
    with tb.group("Open Display Document Flow"):
        page = open_app(tb, page, "Display Document Flow")
        assert f.field("Document Type").read() == "All Document Types"
    with tb.group("Enter journal entry 100000005 and choose Go"):
        f.field("Document Number").set("100000005")
        f.go()
    with tb.group("Select the document of company code 1710, fiscal year 2023, ledger 0L"):
        docs = f.growing_table("Multiple Documents/Documents")
        row = docs.row(where={"Company Code": COMPANY_CODE, "Fiscal Year": "2023", "Ledger": "0L"})
        docs.select(row.number)
        f.dialog("Multiple Documents").action("Select").click()
        assert f.field("Journal Entry").read() == "0100000005"
        assert COMPANY_CODE in f.field("Company Code").read()
        assert f.field("Fiscal Year").read() == "2023"
    with tb.group("Choose Go: the document flow of the journal entry is displayed"):
        f.go()
        page = tb.web.page()
        page.checkbox(id="GLDocumentFlow--GLNode-GLDocumentFlow--glDocFlowGraph-0-checkbox").verify("True", prop="Visible")
    with tb.group("Select all and display as T-accounts"):
        page.checkbox(id="GLDocumentFlow--GLGroup-GLDocumentFlow--glDocFlowGraph-0-checkbox").check()
        f.action("Display as T-Accounts").click()
        page = tb.web.page()
        page.checkbox(id="application-AccountingDocument-impact-component---main--idSelectAllCheckbox").verify("True")
        assert f.virtual_grid("Accounting Impact").count() > 0
    with tb.group("Count the entries and check their ledgers"):
        entries = page.control("ListBox", id="application-AccountingDocument-impact-component---main--AccountingDocumentsListId")
        text = entries.read(prop="InnerText")
        ledgers = [part.split("Creation")[0].strip() for part in text.split("Ledger: ")[1:]]
        print(f"journal entries shown: {len(ledgers)}, ledgers: {ledgers}")
        assert ledgers, "no journal entries listed"
        assert set(ledgers) <= {"0L", "0C", "0E", "2L", "M1", "L1"}, ledgers
        assert "0L" in ledgers


def test_tc841_general_ledger_overview(tb):
    """TC-39: open the General Ledger Overview for USD, key date 31 December, company code 1710, ledger 0L and
    statement version 1799, and check that the G/L Account Balance card and the quick links are shown."""
    f = Fiori(tb)
    with tb.group("Open the launchpad"):
        page = open_launchpad(tb)
    with tb.group("Open General Ledger Overview"):
        page = open_app(tb, page, "General Ledger Overview")
    with tb.group("Set the filters and choose Go"):
        fill(tb, f, "Display Currency", "DisplayCurrency", "USD")
        key_date = f"12/31/{datetime.date.today().year}"
        try:
            f.field("Key Date").set(key_date)
        except TBoxError as e:
            if "VerifyFailed" not in str(e):
                raise
        assert f.field("Key Date").read() in (key_date, f"{datetime.date.today().year}1231")
        fill(tb, f, "Financial Statement Version", "GLAccountHierarchy", "1799")
        fill(tb, f, "Ledger", "Ledger", "0L")
        fill(tb, f, "Company Code", "CompanyCode", COMPANY_CODE)
        f.go()
    with tb.group("The dashboard cards are shown"):
        cards = "application-GeneralLedgerOverview-display-component---mainView--ovpLayout--"
        balance = page.element(id=cards + "card05_GLAccountBalance")
        balance.verify("G/L Account Balance*", prop="InnerText")
        balance.verify("*Assets*USD*", prop="InnerText")
        balance.verify("*Liability and Equity*USD*", prop="InnerText")
        balance.verify("*PnL Result*USD*", prop="InnerText")
        page.element(id=cards + "card06_QuickLinks").verify("Quick Links*Manage Journal Entries*", prop="InnerText")


def test_tc861_automatic_account_determination(tb):
    """TC-43: walk the Automatic Account Determination wizard for Define Tax Accounts (%TX, VST, YCOA), select all
    accounts and review; the review shows the area, subarea and process. The wizard is cancelled, nothing is saved."""
    f = Fiori(tb)
    wizard = "application-GLAccountDetermination-setupAccountAssignments-component---MainWizard--"
    with tb.group("Open the launchpad"):
        page = open_launchpad(tb)
    with tb.group("Open Automatic Account Determination: step 1, Area"):
        page = open_app(tb, page, "Automatic Account Determination")
    with tb.group("Choose area, subarea and process"):
        f.field("Area").set("Financial Accounting")
        f.field("Subarea").set("General Ledger Accounting")
        f.field("Process").set("Define Tax Accounts")
    with tb.group("Step 2, Parameters: transaction group %TX, key VST, chart of accounts YCOA"):
        f.action("Step 2").click()
        page = tb.web.page()
        page.control("ComboBox", id=wizard + "fin.gl.accountDetermination.tax.transactiongroup-select").click()
        page.control("ListItem", params={"Key": "%TX", "ApiType": "sap.ui.core.ListItem"}, visible=True).click()
        f.field("Transaction Key").set("VST")
        f.field("Chart of Accounts").set("YCOA")
        # f.field("Transaction Group").read() returns '' for this select (pack 0.3.11), although scan() shows the value
        page.element(id=wizard + "fin.gl.accountDetermination.tax.transactiongroup-select-labelText").verify(
            "%TX (Tax on Sales/Purchases)", prop="InnerText")
    with tb.group("Step 3: the accounts are shown; select all and review"):
        f.action("Step 3").click()
        assert f.growing_table("Items").count() > 0
        page = tb.web.page()
        page.checkbox(id=wizard + "fin.acc.accountdetermine.list-sa").check()
        page.checkbox(id=wizard + "fin.acc.accountdetermine.list-sa").verify("True")
        f.action("Review").click()
    with tb.group("The review shows the area, subarea and process"):
        page.element(id=wizard + "fin.acc.accountdetermine.expert.review.modulestep").verify(
            "*Area*Financial Accounting*Subarea*General Ledger Accounting*Process*Define Tax Accounts*", prop="InnerText")
    with tb.group("Cancel the wizard without saving"):
        f.action("Cancel").click()
        assert f.field("Area").read() == ""


def test_tc826_display_line_items_in_gl(tb):
    """TC-391: list the line items of G/L account 11001010 in company code 1710 (ledger 0L, all items) in
    Display Line Items in General Ledger, then list the journal entries of company code 1710 in Manage Journal Entries."""
    f = Fiori(tb)
    with tb.group("Open the launchpad"):
        page = open_launchpad(tb)
    with tb.group("Display Line Items in General Ledger: items of account 11001010 are listed"):
        page = open_app(tb, page, "Display Line Items in General Ledger")
        assert f.field("Ledger").read() == "0L (Ledger 0L)"
        fill(tb, f, "Company Code", "CompanyCode", COMPANY_CODE)
        fill(tb, f, "G/L Account", "GLAccount", "11001010")
        f.field("Status").set("All Items")
        f.go()
        items = f.virtual_grid("Line Items")
        assert items.count() > 0
        assert "Journal Entry" in items.headers()
    with tb.group("Manage Journal Entries: journal entries of company code 1710 are listed"):
        tb.open(LAUNCHPAD + "#AccountingDocument-manageV2")
        page = tb.web.page()
        je = "fin.gl.journalentry.manage::sap.suite.ui.generic.template.ListReport.view.ListReport::C_ManageJournalEntryTP--"
        page.textbox(id=je + "listReportFilter-filterItemControl_BASIC-CompanyCode-inner").input(COMPANY_CODE)
        page.button(id=je + "listReportFilter-btnGo").click()
        page.table(id=je + "responsiveTable-Standard").verify("*" + COMPANY_CODE + "*", prop="InnerText")


def test_tc851_balance_sheet_income_statement(tb):
    """TC-393: show the normal balance sheet / income statement of company code 1710 (ledger 0L, statement version
    1799) and check that assets, liabilities and equity, the income statement and the P+L result are shown in USD."""
    f = Fiori(tb)
    with tb.group("Open the launchpad"):
        page = open_launchpad(tb)
    with tb.group("Open Balance Sheet/Income Statement"):
        page = open_app(tb, page, "Balance Sheet/Income Statement")
    with tb.group("Company code 1710, ledger 0L, statement version 1799, normal statement; choose Go"):
        fill(tb, f, "Company Code", "CompanyCode", COMPANY_CODE)
        fill(tb, f, "Statement Version", "FinancialStatementVariant", "1799")
        assert f.field("Ledger").read() == "0L (Ledger 0L)"
        assert f.field("Statement Type").read() == "Normal (Actual - Actual)"
        f.go()
    with tb.group("The statement shows balance sheet and income statement in USD"):
        statement = page.element(css='div[id$="--tree_all"]')
        statement.verify("*ASSETS*USD*Liabilities and Equity*USD*", prop="InnerText")
        statement.verify("*Income Statement*USD*P+L Result*USD*", prop="InnerText")
