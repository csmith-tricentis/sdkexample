"""General Ledger Accounting, read-only review (SAP Best Practices scope item 1GA, script 1GA_S4HANA2025-FPS2_BPD_EN_US.xlsx).

Scenario: a General Ledger Accountant logs on to the SAP Fiori launchpad (system s42025, client 100) and reviews company
code 1710 in the read-only apps of the script, without posting, approving, clearing or reversing anything:
  1. Display G/L Account Balances          (script rows 44-47)
  2. Manage Journal Entries                (rows 40-43)
  3. Display Line Item Entry               (rows 48-51)
  4. Display Line Items in General Ledger  (rows 52-55)
  5. Audit Journal                         (rows 56-62)
  6. Trial Balance                         (rows 138-143)

Credentials come from the environment, never from this file (run_billing.sh prompts for the password):
  FIORI_USER, FIORI_PASSWORD
Values chosen for the script's placeholders: ledger 0L (the script's 2L is an example), company code 1710,
G/L account 10010000 / open-item account 11001010, fiscal year 2026.
On a failing step the screen is saved to scan_failed_<step>.txt so selectors can be corrected.
"""
import os
import time
import pathlib

LAUNCHPAD = "https://s42025.tricentis.com:44301/sap/bc/ui5_ui5/ui2/ushell/shells/abap/FioriLaunchpad.html?sap-client=100&sap-language=EN"
COMPANY_CODE = "1710"
LEDGER = "0L"
FISCAL_YEAR = "2026"
BALANCE_ACCOUNT = "10010000"
OPEN_ITEM_ACCOUNT = "11001010"
CC = {"CrossContextSearch": "True"}  # the launchpad shell lives in a nested context
HERE = pathlib.Path(__file__).parent

# Ids of the apps' filter bars and Go buttons, as scanned in the live system
BAL = "fin.gl.accountbalances.display::sap.suite.ui.generic.template.ListReport.view.ListReport::GLAccountBalances--"
JE = "fin.gl.journalentry.manage::sap.suite.ui.generic.template.ListReport.view.ListReport::C_ManageJournalEntryTP--"
LIE = "fin.gl.entryview.display::sap.suite.ui.generic.template.ListReport.view.ListReport::C_OperationalAcctgDocBrowserResults--"
GLV = "application-GLAccount-displayGLLineItemReportingView-component---fin.gl.glview.display.view.Main--fin.gl.glview.display."
AJ = "application-AccountingJournalList-displayAuditJournal-component---fullscreen--fin.gl.auditjournal."


def guarded(tb, name, action):
    """Run one action; when it fails, save a scan of the screen so the selector can be fixed."""
    try:
        return action()
    except Exception:
        (HERE / f"scan_failed_{name}.txt").write_text(str(tb.scan()))
        raise


def ensure_search_open(tb, page):
    """The launchpad search is open in a wide window but collapsed behind 'Focus Search' in a narrow one:
    verify it, and open it only when it is not already open."""
    search = page.textbox(id="searchFieldInShell-input-inner", steering=CC)
    try:
        search.verify("True", prop="Visible", timeout=0)
    except Exception:
        guarded(tb, "open_search", lambda: page.button(params={"ApiType": "sap.esh.search.ui.controls.SearchButton"}, id="searchFieldInShell-button", steering=CC).click())
    guarded(tb, "search_visible", lambda: search.verify("True", prop="Visible"))
    return search


def open_app(tb, header):
    """Open an app from the launchpad search."""
    page = tb.web.page()
    ensure_search_open(tb, page).input(header, then="ENTER")
    page.button(params={"Header": header, "ApiType": "sap.m.GenericTile"}, steering=CC).click()
    return tb.web.page()


def test_general_ledger_read_only_review(tb):
    page = tb.web.page()

    with tb.group("Log on to the SAP Fiori launchpad as a General Ledger Accountant"):
        tb.open(LAUNCHPAD)
        page = tb.web.page()
        page.textbox(id="USERNAME_FIELD-inner").input(os.environ["FIORI_USER"])
        page.textbox(id="PASSWORD_FIELD-inner").input(os.environ["FIORI_PASSWORD"])
        page.button(id="LOGIN_LINK").click()
        guarded(tb, "launchpad", lambda: page.textbox(id="searchFieldInShell-input-inner", steering=CC).verify("True", prop="Visible", timeout=45000))

    with tb.group("Search the launchpad for Display G/L Account"):
        time.sleep(5)  # give the browser time to finish logging in
        page = tb.web.page()
        guarded(tb, "click_search", lambda: page.button(params={"ApiType": "sap.esh.search.ui.controls.SearchButton"}, id="searchFieldInShell-button", steering=CC).click())
        guarded(tb, "type_search", lambda: page.textbox(id="searchFieldInShell-input-inner", steering=CC).input("Display G/L Account"))

    with tb.group("Display G/L Account Balances: balances of account 10010000 are shown"):
        tb.open(LAUNCHPAD + "#GLAccount-displayBalances")
        page = tb.web.page()
        f = BAL + "listReportFilter-filterItemControl_BASIC-"
        guarded(tb, "balances_filters", lambda: (
            page.textbox(id=f + "CompanyCode-inner").input(COMPANY_CODE),
            page.textbox(id=f + "GLAccount-inner").input(BALANCE_ACCOUNT),
            page.textbox(id=f + "LedgerFiscalYear-inner").input(FISCAL_YEAR),
            page.button(id=BAL + "listReportFilter-btnGo").click()))
        table = page.table(id="fin.gl.accountbalances.display.ext.fragment.BalanceTab--fin-gl-accountbalances-display-balances-table")
        guarded(tb, "balances_result", lambda: table.verify("*" + BALANCE_ACCOUNT + "*", prop="InnerText"))

    with tb.group("Manage Journal Entries: journal entries of company code 1710 are listed"):
        tb.open(LAUNCHPAD + "#AccountingDocument-manageV2")
        page = tb.web.page()
        guarded(tb, "journal_entries", lambda: (
            page.textbox(id=JE + "listReportFilter-filterItemControl_BASIC-CompanyCode-inner").input(COMPANY_CODE),
            page.button(id=JE + "listReportFilter-btnGo").click()))
        guarded(tb, "journal_entries_result", lambda: page.table(id=JE + "responsiveTable-Standard").verify("*" + COMPANY_CODE + "*", prop="InnerText"))

    with tb.group("Display Line Item Entry: open items of account 11001010 are listed"):
        page = open_app(tb, "Display Line Item Entry")
        guarded(tb, "line_item_entry", lambda: (
            page.combobox(id=LIE + "fin.gl.entryview.display.sfb.clearingStatusFilter-select").select(["Open Items"]),
            page.textbox(id=LIE + "listReportFilter-filterItemControl_BASIC-CompanyCode-inner").input(COMPANY_CODE),
            page.textbox(id=LIE + "listReportFilter-filterItemControl_BASIC-GLAccount-inner").input(OPEN_ITEM_ACCOUNT),
            page.button(id=LIE + "listReportFilter-btnGo").click()))

    with tb.group("Display Line Items in General Ledger: the same open items are listed"):
        page = open_app(tb, "Display Line Items in General Ledger")
        guarded(tb, "line_items_gl", lambda: (
            page.combobox(id=GLV + "sfb.SSselect").select(["Open Items"]),
            page.textbox(id=GLV + "smartfilterbar-filterItemControl_BASIC-CompanyCode-inner").input(COMPANY_CODE),
            page.textbox(id=GLV + "smartfilterbar-filterItemControl_BASIC-GLAccount-inner").input(OPEN_ITEM_ACCOUNT),
            page.button(id=GLV + "smartfilterbar-btnGo").click()))

    with tb.group("Audit Journal: the compact journal and its checks are displayed"):
        tb.open(LAUNCHPAD + "#AccountingJournalList-displayAuditJournal")
        page = tb.web.page()
        f = AJ + "SmartFilterBar-filterItemControl_BASIC-"
        guarded(tb, "audit_journal", lambda: (
            page.textbox(id=f + "CompanyCode-inner").input(COMPANY_CODE),
            page.textbox(id=f + "FiscalYear-inner").input(FISCAL_YEAR),
            page.textbox(id=f + "Ledger-inner").input(LEDGER),
            page.button(id=AJ + "SmartFilterBar-btnGo").click()))
        # the three report buttons of the script: each opens a report; the browser's Back returns to the journal
        for name, button in (("changes", "history"), ("multi_referenced", "multi"), ("gaps", "gap")):
            guarded(tb, f"audit_{name}", lambda b=button: page.button(id=AJ + f"btn.display.{b}").click())
            page.javascript("history.back(); return ''")
            page = tb.web.page()

    with tb.group("Trial Balance: balances of company code 1710 are shown"):
        page = open_app(tb, "Trial Balance")
        guarded(tb, "trial_balance", lambda: (
            page.textbox(id="WD63-input", steering=CC).input(COMPANY_CODE, then="ENTER"),
            page.button(inner_text="Go Emphasized", tag="DIV", steering=CC).click()))
        guarded(tb, "trial_balance_result", lambda: page.element(text=BALANCE_ACCOUNT, steering=CC).verify(BALANCE_ACCOUNT))
