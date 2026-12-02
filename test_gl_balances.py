"""General Ledger script (1GA_S4HANA2025-FPS2_BPD_EN_US.xlsx), rows 44-47: Display G/L Account Balances.

Read-only. Credentials come from the environment (run_billing.sh test_gl_balances.py prompts for the password).
The script's placeholders: ledger = system default 0L (the script's 2L is an example), company code 1710,
G/L account 10010000, fiscal year 2026.
"""
import os
import pathlib

LAUNCHPAD = "https://s42025.tricentis.com:44301/sap/bc/ui5_ui5/ui2/ushell/shells/abap/FioriLaunchpad.html?sap-client=100&sap-language=EN"
COMPANY_CODE = "1710"
GL_ACCOUNT = "10010000"
FISCAL_YEAR = "2026"
HERE = pathlib.Path(__file__).parent

P = "fin.gl.accountbalances.display::sap.suite.ui.generic.template.ListReport.view.ListReport::GLAccountBalances--"
FILTER = P + "listReportFilter-filterItemControl_BASIC-"


def step(tb, name, action):
    try:
        return action()
    except Exception:
        (HERE / f"scan_failed_{name}.txt").write_text(str(tb.scan()))
        raise


def test_display_gl_account_balances(tb):
    tb.open(LAUNCHPAD)
    page = tb.web.page()

    # Log on
    page.textbox(id="USERNAME_FIELD-inner").input(os.environ["FIORI_USER"])
    page.textbox(id="PASSWORD_FIELD-inner").input(os.environ["FIORI_PASSWORD"])
    page.button(id="LOGIN_LINK").click()

    # Open Display G/L Account Balances (the tile is labelled F0707 in this system)
    step(tb, "open_app", lambda: tb.open(LAUNCHPAD + "#GLAccount-displayBalances"))
    page = tb.web.page()

    # Make the entries and choose Go
    step(tb, "company_code", lambda: page.textbox(id=FILTER + "CompanyCode-inner").input(COMPANY_CODE))
    step(tb, "gl_account", lambda: page.textbox(id=FILTER + "GLAccount-inner").input(GL_ACCOUNT))
    step(tb, "fiscal_year", lambda: page.textbox(id=FILTER + "LedgerFiscalYear-inner").input(FISCAL_YEAR))
    step(tb, "go", lambda: page.button(id=P + "listReportFilter-btnGo").click())

    # Expected result: the account balances show in the Balances pane
    table = page.table(id="fin.gl.accountbalances.display.ext.fragment.BalanceTab--fin-gl-accountbalances-display-balances-table")
    step(tb, "balances_shown", lambda: table.verify("2", op=">", prop="RowCount"))
