"""Record to Report: Manage Employee Transition and Department Spending (SAP Interactive Demo Script).

Scenario: BestRun launches a bicycle accessories product line. Daniel Sewell (VP R&D, user DSEWELL) creates a cost
center and prepares a position, transfers Angela Garvey (Lead Designer, user AGARVEY) to it, and equips her team. Angela
buys equipment (Ariba Guided Buying), receives it, and an invoice is posted and paid (S/4HANA). She reports travel costs
(Concur). Daniel monitors the costs in the trial balance and the journal entries (S/4HANA).

STATUS: skeleton. Every step below carries the data and the expected result from the script, but the locators are NOT
written yet: they must be explored on the live systems first (tx open / tx scan, see the tbox-coded-tests skill). Each
part skips until its locators exist, so the file runs and reports honestly.

Needed from the environment, never from this file (the persona links are the 'Click here' entries in script section 2.1.1):
    R2R_DSEWELL_URL, R2R_AGARVEY_URL      access URL of each persona
    R2R_DSEWELL_PASSWORD, R2R_AGARVEY_PASSWORD
    R2R_INITIALS                          your initials, for the cost center US10_<XX> (script step 4.1.1 action 5)

Run one part at a time against a shared session; later parts need what earlier parts created (cost center, PR number).
"""
import datetime
import os

import pytest

CC = {"CrossContextSearch": "True"}   # controls inside a nested frame (SuccessFactors search suggestions)
COST_CENTER_TEMPLATE = "US10_TEMP"
COST_CENTER = f"US10_{os.environ.get('R2R_INITIALS', 'XX')}"
POSITION = "Lead Designer Accessories (3001075)"
OLD_POSITION = "Lead Designer (3000802)"
EMPLOYEE = "AGARVEY"

HOTEL = {"vendor": "Hilton Hotels", "city": "Syosset, New York", "payment": "Cash", "amount": "1168.5",
         "purpose": "R&D Training", "receipt": "Receipt"}
DINNER = {"vendor": "LaFamiglia Restaurant", "payment": "Cash", "amount": "52.27", "receipt": "Receipt"}
TAXI = {"vendor": "Syosset Cab Co", "payment": "Cash", "amount": "105.00", "receipt": "Receipt"}
EXPENSE_TOTAL = "$1,325.77"   # 1168.5 + 52.27 + 105.00


def _pending(part):
    pytest.skip(f"{part}: locators not explored yet (explore the live system with tx scan first)")


def test_00_prerequisite_reset_agarvey_position(tb):
    """Script 3.1: verify AGARVEY holds position Lead Designer (3000802), and that Lead Designer Accessories (3001075)
    is 'To Be Hired' = Yes with an empty Cost Center."""
    with tb.step("SuccessFactors Employee Transfer: AGARVEY Job Data history shows Position " + OLD_POSITION):
        _pending("3.1 reset")


def test_01_create_cost_center(tb):
    """4.1.1 (DSEWELL, S/4HANA): Manage Cost Centers, variant 'New Cost Center', copy template, create the cost center."""
    # Locators below were explored live on 2026-12-11 (S/4HANA launchpad as DSEWELL, signed in by hand: the persona
    # smartlink asks for an SAP Solution Experience sign-in that is not automated here).
    with tb.step("Launchpad: open Cost Management, then the Manage Cost Centers tile"):
        page = tb.web.page(title="Home")
        page.button(params={"Header": "Cost Management", "Subheader": "Processes and Flows",
                            "ApiType": "sap.m.GenericTile"}, visible=True).click()
        page.button(params={"Header": "Manage Cost Centers", "Subheader": "",
                            "ApiType": "sap.m.GenericTile"}, visible=True).click()   # opens a new tab

    with tb.step("Manage Cost Centers: view 'New Cost Center', Go: the template " + COST_CENTER_TEMPLATE + " is listed"):
        page = tb.web.page(title="Manage Cost Centers")
        page.button(id="fin.co.costcenter.manage.v2::sap.suite.ui.generic.template.ListReport.view.ListReport::"
                       "C_CostCenter--template::PageVariant-vm-trigger", params={"ApiType": "sap.m.Button"},
                    visible=True).click()
        page.element(inner_text="New Cost Center", visible=True).click()
        page.button(inner_text="Go", visible=True).click()
        page.link(inner_text=COST_CENTER_TEMPLATE).verify(COST_CENTER_TEMPLATE, timeout=30000)

    LIST = "fin.co.costcenter.manage.v2::sap.suite.ui.generic.template.ListReport.view.ListReport::C_CostCenter"
    FORM = ("fin.co.costcenter.manage.v2::sap.suite.ui.generic.template.ObjectPage.view.Details::C_CostCenter"
            "--GeneralInformation1::")
    with tb.step(f"Copy the template: the form 'New Cost Center ({COST_CENTER_TEMPLATE})' opens"):
        # tick the row of the template (first checkbox of the result table), then Copy; Copy opens a new tab
        page.checkbox(params={"ApiType": "sap.m.CheckBox"}, visible=True, index=1).check()
        page.button(id=f"{LIST}--CopyButton", params={"ApiType": "sap.m.Button"}, visible=True).click()
        page = tb.web.page(title="New Cost Center*")

    with tb.step(f"Create cost center {COST_CENTER}: the page is titled '{COST_CENTER} ({COST_CENTER})'"):
        today = datetime.date.today().strftime("%d.%m.%Y")
        for field, value in (("CostCenterForEdit", COST_CENTER), ("CostCenterName", COST_CENTER),
                             ("CostCenterDescription", COST_CENTER)):
            page.textbox(id=f"{FORM}{field}::Field-input", type="Text", visible=True,
                         steering={"FireEvent": "input;change"}).input(value)
        page.textbox(id=f"{FORM}ValidityStartDate::Field-datePicker-inner", type="text", tag="INPUT", visible=True,
                     steering={"FireEvent": "input;change"}).input(today)
        page.button(id="fin.co.costcenter.manage.v2::sap.suite.ui.generic.template.ObjectPage.view.Details::"
                       "C_CostCenter--activate", params={"ApiType": "sap.m.Button"}, visible=True).click()
        tb.web.page(title=f"{COST_CENTER} ({COST_CENTER})*")   # raises when the cost center was not created
    # not explored: the 'Home' button of the script's action 6


def test_02_manage_position(tb):
    """4.1.1 (DSEWELL, SuccessFactors): Manage Positions, Make Correction, To Be Hired = Yes, Cost Center = COST_CENTER, Save.
    The cost center replicates S/4HANA -> SuccessFactors every 3 minutes: wait or retry before entering it."""
    # Explored live on 2026-12-11 (SuccessFactors, DSEWELL). The position already held cost center US10_8129 from an
    # earlier run and was kept as it was by decision: the later parts must use the cost center the position really has.
    with tb.step("Launchpad: Human Resource Management, tile 'Success Factors Employee Transfer' (opens a new tab)"):
        page = tb.web.page(title="Home")
        page.button(params={"Header": "Human Resource Management", "ApiType": "sap.m.GenericTile"}, visible=True).click()
        page.button(params={"Header": "Success Factors Employee Transfer", "Subheader": "",
                            "ApiType": "sap.m.GenericTile"}, visible=True).click()

    with tb.step("SuccessFactors: search 'Manage Positions' and open it"):
        page = tb.web.page(title="Home - SAP SuccessFactors")
        page.textbox(type="text", params={"AriaLabel": "Search for actions or people"}, tag="INPUT", visible=True,
                     steering={"FireEvent": "input;change", "CrossContextSearch": "True"}).input("Manage Positions")
        page.element(inner_text="Manage Positions", visible=True, tag="LI", steering=CC).click()   # opens a new tab

    # NOT automated: the 'object type' and 'record' boxes of Manage Positions are custom comboboxes that tx cannot type
    # into (select 'Positions', then 'Lead Designer Accessories (3001075)'); they were set by hand. Then:
    #   page.button(params={"AriaLabel": "Take Action"}, tag="BUTTON", visible=True).click()
    #   a link 'Make Correction' (id 2274_0 in the explored run, generated: find it by its text)
    # To Be Hired (combobox 'To Be Hired'), Cost Center (combobox 'Cost Center') and Save follow; their selection
    # could not be driven either. Read-back that works: the page text 'To Be Hired\t\r\nYes'.
    _pending("4.1.1 position: object and record selection, edit fields")


def test_03_transfer_employee(tb):
    """4.1.2 (DSEWELL, SuccessFactors): AGARVEY, Job Data, edit Position and Organization, Job Information, effective
    today, Position = POSITION, Save. Review: Position shows 'Lead Designer Accessories' and the Cost Center is verified."""
    with tb.step(f"Employee {EMPLOYEE} is assigned to {POSITION}"):
        _pending("4.1.2 transfer")


def test_04_purchase_requisition_and_approval(tb):
    """4.2.1 (AGARVEY or DSEWELL, Ariba Guided Buying; cost center replication to Ariba takes about 3 minutes):
    IT Hardware & Services > Computers 'Dell XPS 13 9380 Platinum computer'; Phones 'Apple iPhone 14 Pro 128GB', add to
    cart, check out, submit, view requisition. Approver Daniel Sewell approves from Notifications (the PR number differs
    per run: read it, never hard-code PR1149)."""
    with tb.step("Submit the equipment requisition and approve it"):
        _pending("4.2.1 requisition")


def test_05_purchase_order_and_goods_receipt(tb):
    """4.2.2: status 'Approved', note the PO under Summary, check the two EP items under 'Your requests', then
    'To Receive' > Receive All > Submit for each item > Submit."""
    with tb.step("Confirm the approved request and post the goods receipt"):
        _pending("4.2.2 PO and goods receipt")


def test_06_supplier_invoice_and_payment(tb):
    """4.2.3 (S/4HANA): Create Supplier Invoice (dates = today, amount and PO from the run: the script's 2108 and
    4500596113 are from the recorded demo), check the PO process flow, then Manage Supplier Line Items, supplier
    USSU-CIG05, Create Single Payment, Create, Accept, and check Cleared Items."""
    with tb.step("Post the supplier invoice and pay it"):
        _pending("4.2.3 invoice and payment")


def test_07_expense_report(tb):
    """4.3.1 (AGARVEY, Concur): Create Report (name and cost object = COST_CENTER); hotel with itemization (room rate and
    tax per day), dinner and taxi; Submit Report; accept the agreement; confirm the total EXPENSE_TOTAL; status 'Submitted'."""
    with tb.step(f"Submit expense report {COST_CENTER} totalling {EXPENSE_TOTAL}"):
        _pending("4.3.1 expense report")


def test_08_monitor_department_costs(tb):
    """4.4.1 (DSEWELL, S/4HANA): Trial Balance filtered on COST_CENTER, Display Line Items in General Ledger (expand all),
    Manage Journal Entries: reference, reference document type, Related Documents and the document flow."""
    with tb.step(f"Trial Balance for cost center {COST_CENTER} shows the postings"):
        _pending("4.4.1 monitoring")
