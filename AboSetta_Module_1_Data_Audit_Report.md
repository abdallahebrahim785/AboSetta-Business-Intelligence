# Abo Setta — Module 1: Business Understanding & Data Audit

**Documentation version:** v1  
**Data Dictionary:** `AboSetta_Data_Dictionary_Updated_v2_2026-12-13.xlsx`  
**ERD:** `AboSetta_ERD_v1_2026-12-13.mmd` / PDF  
**Source backup:** `AboSetta_FULL_Backup_Realistic_Fictional_Names_2026-12-10 (1).json`  
**Backup version:** 4  
**Backup timestamp:** 2026-12-10T23:00:00.000Z  
**Generated:** 2026-12-13

## 1. Scope and source

This documentation describes the supplied Abo Setta simulated/fictional full backup. Findings describe this backup snapshot only and must not be presented as facts about the real business. Raw source records were not modified. Nested invoice items, supplier purchase items, and supplier purchase payments were flattened into three analytical child tables for documentation and downstream analysis.

## 2. Inventory

- Total documented tables: **28** (25 source collections + 3 derived tables)
- Non-empty tables: **21**
- Empty source collections: **7**
- Data Dictionary fields: **280** across 21 non-empty tables
- Derived tables: `invoice_items` (2,010 rows), `purchase_items` (242 rows), `purchase_payments` (15 rows)

Empty collections: `categories`, `scheduledReports`, `stockTransfers`, `cycleCounts`, `partners`, `partnerTransactions`, `accountOffsets`. No columns or relationships were invented for these collections.

## 3. Business domains represented

The snapshot contains master data (customers, suppliers/importers, products, branches, users, sales), commercial transactions (invoices and supplier purchases), inventory (balances and movements), financial records (ledger, expenses, treasury additions, payments and returns), and operational workflow/observability (approvals, audit, notifications, settings).

## 4. Key structure findings

- `invoices.accountPartyType + accountPartyId` is the reliable party discriminator/reference pair. Customer-party invoices resolve to `customers`; importer and supplier party records resolve to `suppliers` in this snapshot. Do not use `invoices.customerId` alone as a customer FK.
- `ledger.partyType + partyId` is also polymorphic; current supplier/importer party records resolve to `suppliers`.
- `invoice_items.productId` is empty in all 2,010 lines, with `manual=True` and `trackStock=False`; do not connect invoice lines to `products` in the ERD.
- `purchase_items.productId` is populated and resolves to `products` for all 242 lines.
- `approvals` is a separate workflow table linked to invoices by `invoiceId`; it is not a replacement for current invoice line items.
- `inventoryMovements.reference` is operation-dependent and is not one universal FK.
- `notifications.detail` contains invoice numbers: 404 extracted; 396 match current `invoices.number`; 8 notification rows refer to 6 distinct unmatched invoice numbers. These six numbers have audit records, but absence reason in the current invoice snapshot is not established.
- `audit.detail` is semi-structured free text; no explicit entity ID/reference ID field guarantees referential integrity.

## 5. Direct relationships

The workbook sheet `Direct Relationships` contains the complete documented candidate list and evidence. Confirmed direct reference candidates include:

- `customers.branchId` → `branches.id`
- `sales.branchId` → `branches.id`
- `invoices.branchId` → `branches.id`
- `invoices.salesId` → `sales.id`
- `invoices.supplierId` → `suppliers.id`
- `invoices.createdById` → `users.id`
- `invoice_items.invoice_id` → `invoices.id` (derived from nested `invoices.items`, not a standalone source FK column)
- `approvals.invoiceId` → `invoices.id`
- `supplierPurchases.supplierId` → `suppliers.id`
- `supplierPurchases.branchId` → `branches.id` (sparsely populated)
- `purchase_items.purchase_id` → `supplierPurchases.id` (derived from nested `supplierPurchases.items`)
- `purchase_payments.purchase_id` → `supplierPurchases.id` (derived from nested `supplierPurchases.payments`)
- `purchase_items.productId` → `products.id`
- `inventoryBalances.productId` → `products.id` (1:1 in this snapshot only)
- `inventoryMovements.productId` → `products.id`
- `returns.invoiceId` → `invoices.id` (single observed row)
- `ledger.invoiceId` → `invoices.id` (two observed references)

The observed one-to-one patterns for `inventoryBalances`, `returns`, and `ledger` are sample-level observations, not proof of database uniqueness constraints. `ledger.purchaseId` is empty in all 302 rows and is not modeled as a confirmed relationship.

## 6. Primary-key audit

The `Primary Key Audit` sheet checks `id` uniqueness and missingness in the current snapshot. All populated source tables with an `id` column passed this check in the earlier validation. `settings` has no `id` column; its `key` values are unique across the three current rows and are a candidate natural key, but no declared PK constraint is available. `invoice_items` and `purchase_items` have no `id` column and need logical line keys (for example, parent ID plus line position) during warehouse modeling. `purchase_payments` has unique nested payment IDs in this snapshot.

## 7. Data quality and missingness interpretation

Missing and blank values are profiled separately in the workbook. Blankness is not automatically an error. Examples already investigated:

- `invoices.shippingAddress` is blank in the snapshot while `shippingRequired=False` for all invoices.
- `invoice_items.productId` is blank by design/observed manual-line pattern; no catalog FK is available for those lines.
- `ledger.treasuryEffect` is missing on `manual_balance` rows; interpret conditionally by ledger kind/source.
- Cancellation/archive fields are populated for cancelled invoices and absent for active/new invoices, consistent with lifecycle context.
- `customers.branchId` is blank for three records; no forced assignment is justified.

Do not globally drop, fill, or replace missing values. Cleaning rules belong in Module 2 and must preserve the raw source.

## 8. Unresolved references and limitations

- Five `supplier_purchase` inventory movement rows (four distinct purchase IDs) do not resolve to current `supplierPurchases` records. Preserve and flag for lineage review.
- Five `delete_party_reversal` movement references point to deleted supplier IDs; audit records support that these are deletion-related historical references.
- Six unique invoice numbers referenced by notifications are absent from current invoices but present in audit. Cause is unknown from this backup alone.
- `settings` has no `id`; assess `key` uniqueness before defining a key.
- Empty collections have no available schema in this backup.
- Pandas dtypes in the workbook are inferred from JSON values; they are not original database SQL types or formal DDL.

## 9. ERD interpretation

The ERD shows direct, populated identifier relationships. Polymorphic and text-derived references are documented separately and must not be mistaken for enforced foreign keys. Dashed conceptual links in the PDF are reference/lineage hints only.

## 10. Files in this package

- `AboSetta_Data_Dictionary_Updated_v2_2026-12-13.xlsx`
- `AboSetta_ERD_v1_2026-12-13.mmd`
- `AboSetta_ERD_v1_2026-12-13.pdf`
- `AboSetta_ERD_v1_2026-12-13.dot`
- `AboSetta_Module_1_Data_Audit_Report.md`

