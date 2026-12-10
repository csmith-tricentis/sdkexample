# SAP OData APIs for test data (`f.data`): setup, lookups, and independent checks

Read this when a test needs data it should not build through the UI: a document that already exists (a PO open for goods
receipt), stock before and after, or a document the test then edits. The `sapui5-fiori` pack owns the generic SAP OData
client on `Fiori(tb).data`, using the signed-in browser's SAP session (no passwords, automatic CSRF token fetch on writes,
V2/V4 normalization) and recording every call as a step on the session. **The step a test asserts always goes through the UI.**

## Generic OData client (any API, any entity, any custom field)

Works against every registered V2 or V4 service on the system without generating release-specific schemas first:

```python
from tricentis_automation.fiori import Fiori

f = Fiori(tb)
catalog = f.data.apis()                                 # SapApiCatalog(v2=[...], v4=[...])
statuses = f.data.check(["API_MATERIAL_STOCK_SRV", "API_PURCHASEORDER_2"])  # SapApiStatus[]

svc = f.data.api("API_MATERIAL_STOCK_SRV")
meta = svc.metadata()                                   # SapServiceMetadata (entity_sets with keys & properties)
entity = svc.entity("A_MatlStkInAcctMod")
entity.fields()                                         # property names from $metadata (incl. YY1_* / ZZ*)
rows = entity.list(filter="Material eq 'TG0011' and Plant eq '1710'", top=5)  # SapEntityRecord[] (.fields + .raw_json)

po_set = f.data.api("API_PURCHASEORDER_PROCESS_SRV").entity("A_PurchaseOrder")
one = po_set.get("'4500000001'", expand=["to_PurchaseOrderItem"])  # SapEntityRecord
created = po_set.create({"PurchaseOrderType": "NB", "Supplier": "17300001"})  # POST with automatic CSRF; reactive $metadata hint on 400
po_set.update("'4500000001'", {"CorrespncInternalReference": "REF-2"})        # MERGE/PATCH with automatic CSRF
```

For low-level same-origin calls (such as deep inserts or custom endpoints): `f.data.request("POST", "/sap/opu/odata/...", body=...)` returns `SapRawResponse(status, body)`.
If your team wants strongly typed wrappers generated from your own SAP system's `$metadata` EDMX, see the opt-in generator at `sdk/generator/scripts/generate_sap_apis.py`.

## Quick CLI probe (`tx js`, read only)

To check which APIs a login can reach from the shell without writing Python:

```bash
tx js "$(cat .claude/skills/sapui5-fiori/references/sap-apis.js)"
tx js "var check='API_MATERIAL_STOCK_SRV,API_PURCHASEORDER_2'; $(cat .claude/skills/sapui5-fiori/references/sap-apis.js)"
```

- A catalog lists what is registered; whether this user may call each one, only `check` tells.
- An admin registers missing V2 services in `/IWFND/MAINT_SERVICE`, V4 service groups in `/IWFND/V4_ADMIN`, and user access via `S_SERVICE`.

## Which API backs a task (MM)

| Task | Released API |
| --- | --- |
| Purchase orders: find, create, read | `API_PURCHASEORDER_PROCESS_SRV` (V2), `API_PURCHASEORDER_2` (V4 reads) |
| Purchase requisitions | `API_PURCHASEREQ_PROCESS_SRV` (V2), `API_PURCHASEREQUISITION_2` (V4) |
| Stock of a material | `API_MATERIAL_STOCK_SRV` (V2) |
| Goods movements (receipt, issue, scrapping) and their reversal | `API_MATERIAL_DOCUMENT_SRV` (V2) |
| Materials, suppliers and customers | `API_PRODUCT_SRV`, `API_BUSINESS_PARTNER` (V2) |
| Supplier invoices, contracts, info records | `API_SUPPLIERINVOICE_PROCESS_SRV`, `API_PURCHASECONTRACT_PROCESS_SRV`, `API_INFORECORD_PROCESS_SRV` |

## What to know before you use one

- V2 and V4 differ: `list`, `get`, and `create` normalize V2 (`d.results`, `$format=json`) and V4 (`value`, `ServiceGroups` lookup),
  but date formats (`/Date(...)/` vs ISO) and entity/property names follow `$metadata` (`entity.fields()` or `svc.metadata()`).
- On HTTP 400 with an unknown property name, `f.data` inspects `$metadata` reactively and suggests nearest valid property names.
- A V4 write can fail on a system whose virus-scan profile `/IWBEP/V4/ODATA_UPLOAD` is not active (SAP note 3027559): read over V4, write over V2 (`API_PURCHASEORDER_PROCESS_SRV`).
- The Fiori apps call their own non-released OData services in the browser network log: use them only to explore, never in a test.
- Do not call SAP APIs with external HTTP clients (`requests`, `urllib`, `fetch`) from a test: always use `f.data` so calls are logged in test steps and reuse the signed-in browser session.
