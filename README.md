# AboSetta | End-to-End Data Analytics & Business Intelligence

An end-to-end data analytics and business intelligence project developed as part of the **HVIA Internship**. The project transforms a fictional/anonymized business backup into validated analytical datasets, an automated ETL pipeline, a dimensional data warehouse, a Power BI reporting solution, and customer segmentation insights.

## Live Power BI Report

**[Open the AboSetta Power BI Dashboard](https://app.powerbi.com/groups/me/reports/c3d6ac2c-8f51-47ab-bc5c-ebfc7ed9800a/b6a800506660f7d3131f?experience=power-bi)**

> Access to the live report may depend on Power BI sign-in and the report owner's sharing permissions.

> **Data notice:** The AboSetta dataset is fictional/anonymized and may contain modified business values. The project therefore emphasizes data structure, relationships, validation, analytical workflow, and responsible interpretation rather than treating every amount as verified real-world business performance. Currency is not independently confirmed; monetary values are shown without assuming EGP.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Business Objectives](#business-objectives)
- [Project Architecture](#project-architecture)
- [Dataset Overview](#dataset-overview)
- [Project Workflow](#project-workflow)
  - [Module 1 — Business Understanding & Data Audit](#module-1--business-understanding--data-audit)
  - [Module 2 — Data Cleaning & Quality Rules](#module-2--data-cleaning--quality-rules)
  - [Module 3 — ETL Pipeline & Automation](#module-3--etl-pipeline--automation)
  - [Module 4 — Unified Data Model & Data Warehouse](#module-4--unified-data-model--data-warehouse)
  - [Module 5 — KPI Dashboard & BI Reporting](#module-5--kpi-dashboard--bi-reporting)
  - [Module 6 — Customer Segmentation & Behavior](#module-6--customer-segmentation--behavior)
- [Power BI Report Pages](#power-bi-report-pages)
- [Customer Segmentation Results](#customer-segmentation-results)
- [Data Model & Important Modeling Decisions](#data-model--important-modeling-decisions)
- [Validation Summary](#validation-summary)
- [Technology Stack](#technology-stack)
- [Repository Structure](#repository-structure)
- [How to Use the Project](#how-to-use-the-project)
- [Limitations & Responsible Interpretation](#limitations--responsible-interpretation)
- [Potential Future Improvements](#potential-future-improvements)

---

## Project Overview

AboSetta is a business analytics project built around a supplied full-backup dataset representing an anonymized retail/trading business. The source included operational and financial records such as customers, products, invoices, invoice lines, supplier purchases, payments, inventory movements, ledger entries, expenses, returns, and supporting operational records.

The project follows a complete analytics lifecycle:

1. Understand the business context and inspect the raw data.
2. Validate the source structure and establish data quality rules.
3. Build a repeatable ETL workflow.
4. Transform the data into a dimensional warehouse.
5. Develop a multi-page Power BI dashboard for business monitoring.
6. Add customer-level behavioral analysis using RFM segmentation.

The final outcome is more than a collection of charts: it is a structured workflow connecting source-data inspection, data engineering, analytical modeling, and business-facing reporting.

## Business Objectives

The project was designed to support analysis across several business areas:

- **Sales:** monitor customer sales, invoice activity, sales trends, discounts, branches, and products.
- **Purchases & suppliers:** analyze supplier purchases, purchasing activity, and supplier payments.
- **Financial activity:** review recorded expenses, collections, and cash-flow indicators.
- **Inventory & operations:** understand available stock, stock movements, inbound/outbound quantities, and product-level changes.
- **Customer intelligence:** understand customer value and purchasing behavior, identify valuable customer segments, and support more focused retention decisions.

The dashboard is intended as a decision-support layer. Its results should be interpreted in light of the dataset limitations documented below.

## Project Architecture

```text
Source Backup (JSON)
        |
        v
Source Inspection & Data Audit
        |
        v
Validated Clean CSV Exports
        |
        v
ETL Pipeline
  Extract -> Transform -> Load
        |
        v
Processed Analytical Data (Parquet)
        |
        v
Dimensional Data Warehouse
  8 Dimensions + 12 Fact Tables
        |
        +------------------------------+
        |                              |
        v                              v
Power BI Semantic Model        Customer RFM Analysis
        |                              |
        v                              v
Six-Page BI Dashboard <------ Customer Segments
        |
        v
Business Insights & Decision Support
```

---

## Dataset Overview

### Source

- **Source backup:** `AboSetta_FULL_Backup_Realistic_Fictional_Names_2026-12-10 (1).json`
- **Backup version:** Version 4
- **Backup date:** 10 December 2026
- **Source format:** JSON
- **Prepared analytical exports:** 22 validated CSV datasets

The original backup contained 25 source collections. At the initial audit stage, 18 collections were non-empty and 7 were empty. The initial audit found no exact duplicate source rows.

The analytical workflow also generated derived datasets for invoice lines, purchase lines, and related transaction-level structures where needed.

### Main Business Entities

The source and warehouse cover records related to:

- Customers
- Products
- Suppliers
- Branches
- Sales representatives
- Users
- Locations
- Invoices and invoice items
- Invoice payments
- Supplier purchases and purchase items
- Supplier purchase payments
- Inventory balances and movements
- Ledger transactions
- Expenses
- Returns
- Treasury additions

The source is a backup of an operational application, not a purpose-built analytics dataset. Consequently, some relationships are polymorphic and some foreign-key-like fields are incomplete. Those cases were explicitly considered during modeling.

---

## Project Workflow

### Module 1 — Business Understanding & Data Audit

**Objective:** understand the supplied business backup, identify the available entities, and establish a reliable baseline before transforming any data.

Main activities:

- Inspected the full JSON backup and its collection structure.
- Reviewed the available business entities and their fields.
- Distinguished populated collections from empty collections.
- Examined identifiers, potential keys, data types, timestamps, and relationships.
- Investigated missing values and source-specific field behavior.
- Identified polymorphic references and fields that should not be treated as ordinary foreign keys.
- Documented the source structure and initial data-quality observations.

**Initial audit baseline:**

| Check | Result |
|---|---:|
| Source collections | 25 |
| Non-empty collections | 18 |
| Empty collections | 7 |
| Exact duplicate source rows | 0 |

The audit also identified important source behaviors, including invoice party types, optional shipping fields, incomplete branch references, and polymorphic inventory movement references.

**Deliverable:** initial data audit documentation and source-structure understanding.

### Module 2 — Data Cleaning & Quality Rules

**Objective:** prepare consistent analytical exports while preserving source meaning and avoiding unsupported data corrections.

Main activities:

- Produced 22 clean CSV exports from the source datasets.
- Validated exported schemas and column structures.
- Checked non-date and date field consistency.
- Checked timestamp precision.
- Compared exported row counts, columns, and missing-value patterns with the source.
- Preserved meaningful nulls and source-specific missingness.
- Retained suspicious financial records and duplicate business-line candidates for investigation rather than silently deleting or changing them.
- Kept audit and financial exceptions available for traceability.

**Recorded validation results:**

| Validation | Passed |
|---|---:|
| Structure checks | 29 / 29 |
| Non-date field checks | 255 / 255 |
| Date field checks | 39 / 39 |
| Timestamp precision checks | 28 / 28 |
| Export row/column/missingness mismatches | 0 |

No raw source records were manually rewritten merely to make the data appear cleaner. Decisions were documented so downstream analysis could distinguish source facts from analytical assumptions.

**Deliverable:** 22 validated clean CSV datasets.

### Module 3 — ETL Pipeline & Automation

**Objective:** create a repeatable pipeline that moves the validated source exports into structured analytical data.

The ETL workflow was organized into three stages:

- **Extract:** load the 22 validated CSV datasets into staging tables.
- **Transform:** apply documented structural and analytical transformations, standardize data for downstream use, and prepare derived transaction-level datasets.
- **Load:** write processed analytical outputs in Parquet format for the warehouse and Power BI workflow.

The pipeline was organized into separate folders for staging data, processed data, ETL code, logs, reports, and notebooks.

A source-null sentinel (`__ABOSETTA_NULL_VALUE__`) was used during extraction where required to preserve the distinction between source nulls and ordinary text values.

**Main engineering principles:**

- Keep source data separate from processed outputs.
- Make transformation steps reproducible.
- Preserve traceability between source records and analytical outputs.
- Avoid silently dropping source exceptions.
- Produce structured outputs suitable for analytical modeling.

**Deliverable:** an automated ETL script and supporting pipeline/report artifacts.

### Module 4 — Unified Data Model & Data Warehouse

**Objective:** organize the processed datasets into a dimensional model that supports consistent analysis across business functions.

The warehouse contains:

- **8 dimension tables**
- **12 fact tables**

#### Dimension tables

| Dimension | Purpose |
|---|---|
| `DimCustomer` | Customer attributes and customer identifiers |
| `DimProduct` | Product attributes |
| `DimSupplier` | Supplier and importer-related party attributes |
| `DimBranch` | Branch information |
| `DimSales` | Sales representative information |
| `DimUser` | Application user information |
| `DimLocation` | Inventory/location attributes |
| `DimDate` | Calendar attributes for time-based analysis |

#### Fact tables

| Fact table | Analytical subject |
|---|---|
| `FactInvoices` | Invoice-level transactions |
| `FactInvoiceItems` | Invoice line items |
| `FactInvoicePayments` | Payments recorded against invoices |
| `FactSupplierPurchases` | Supplier purchase transactions |
| `FactPurchaseItems` | Purchase line items |
| `FactPurchasePayments` | Supplier purchase payments |
| `FactInventoryMovements` | Inventory movement transactions |
| `FactInventoryBalances` | Inventory balance snapshots |
| `FactLedger` | Ledger transactions |
| `FactExpenses` | Expense records |
| `FactReturns` | Return transactions |
| `FactTreasuryAdditions` | Treasury additions |

#### Relationship validation

The warehouse validation recorded:

| Validation | Result |
|---|---:|
| Fact-to-dimension relationships | 37 / 37 passed |
| Fact-to-fact relationships | 4 / 4 passed |
| Total relationship validations | 41 / 41 passed |
| Orphan keys | 0 |

The warehouse design uses surrogate keys for dimensional analysis while retaining source identifiers for traceability. An ERD and warehouse design report were also prepared.

**Deliverables:** 8 dimensions, 12 facts, relationship validation outputs, an ERD, and a warehouse design report.

### Module 5 — KPI Dashboard & BI Reporting

**Objective:** build a business-facing Power BI report that brings the warehouse metrics together in a navigable, multi-page analytical experience.

The report was developed in Power BI Desktop using the warehouse outputs, a semantic model, DAX measures, and report-level filtering.

The completed report contains six pages:

1. Overview / نظرة عامة
2. Sales & Revenue / المبيعات
3. Purchases & Suppliers / المشتريات والموردين
4. Financial / المالية
5. Inventory & Operations / المخزون
6. Customer Intelligence / ذكاء العملاء

The report includes KPI cards, time-based analysis, category and entity comparisons, and detailed customer-level information. The page-by-page breakdown is provided in the next section.

### Module 6 — Customer Segmentation & Behavior

**Objective:** extend descriptive reporting with customer-level behavioral analysis using Recency, Frequency, and Monetary value.

The analysis was developed in Python using the warehouse invoice, customer, and date datasets. The resulting customer segmentation output was then imported into Power BI and connected to the customer dimension.

Key steps:

1. Selected valid customer invoices only.
2. Excluded cancelled and draft invoices.
3. Joined invoices to customer and date dimensions.
4. Calculated Recency, Frequency, and Monetary metrics.
5. Scored customers using percentile-based RFM scoring.
6. Assigned rule-based behavioral segments.
7. Retained customers with no purchases as a separate `No Purchases` group.
8. Independently checked the generated RFM results and integrated the output into the Power BI semantic model.

**Validated analysis population:**

| Metric | Result |
|---|---:|
| Customer dimension records | 44 |
| Customers with purchases | 43 |
| Customers with no purchases | 1 |
| Valid customer invoices | 171 |
| Customer revenue represented in RFM analysis | 266,482 |
| RFM snapshot date | 2026-12-11 |

The segmentation output contains 44 customer records, including the customer with no purchase history.

**Deliverables:** customer RFM analysis, customer segment outputs in CSV and Parquet, an executed analysis notebook, and a segmentation report.

---

## Power BI Report Pages

The following describes the six completed report pages and their analytical purpose.

### 1. Overview / نظرة عامة

**Purpose:** provide a high-level view of the business and its key operating indicators.

Main KPI areas include:

- Total customer sales
- Customer invoice count
- Average invoice value
- Total collections
- Collection rate

Main analysis includes:

- Sales trend over time
- Top customers by sales
- Top sold products by quantity
- Sales distribution by weekday

This page acts as the report's starting point, helping users understand the overall activity before exploring individual business functions.

### 2. Sales & Revenue / المبيعات

**Purpose:** analyze customer sales performance, sales movement, product activity, and discount behavior.

Recorded KPI results include:

| KPI | Recorded result |
|---|---:|
| Monthly sales growth | -10.26% |
| Active customers | 43 |
| Total sold quantity | 1,115 |
| Total discounts | 4,074 |
| Discount rate | 1.5% |

Main visuals include:

- Monthly sales change using a waterfall visual
- Sales by branch
- Product performance using a scatter visual
- Discount analysis by customer/sales segment

**Interpretation note:** customer sales measures must exclude non-customer invoice parties, drafts, and cancelled invoices. The source contains importer and supplier invoices as well as customer invoices, so filtering by party type is essential.

### 3. Purchases & Suppliers / المشتريات والموردين

**Purpose:** monitor supplier purchasing activity and the relationship between purchase values and supplier payments.

KPI areas include:

- Total purchases value
- Number of purchase invoices
- Average purchase invoice value
- Supplier payments
- Purchase payment percentage

Recorded invoice count: **70 non-cancelled supplier purchases**.

Main visuals include:

- Monthly purchase activity
- Top suppliers by purchase value
- Monthly purchases compared with supplier payments

The report distinguishes supplier purchase activity from customer sales and uses the purchase/payment facts for the relevant measures.

### 4. Financial / المالية

**Purpose:** provide visibility into recorded expenses, collections, and cash-flow activity.

Recorded KPI results:

| KPI | Recorded result |
|---|---:|
| Total expenses | Approximately 90K |
| Net cash flow | Approximately 26.30K |
| Cash-flow coverage | 117.43% |
| Average expense | Approximately 1.59K |

Main visuals include:

- Monthly cash-flow activity
- Top expense reasons
- Monthly net cash flow
- Daily expense activity

Expense analysis uses the available reason/narrative field because the source does not provide a reliable standardized expense category.

### 5. Inventory & Operations / المخزون

**Purpose:** monitor current stock availability and inventory movement activity.

Recorded KPI results:

| KPI | Recorded result |
|---|---:|
| Current stock quantity | 9,094.70 |
| Products available | 177 |
| Out-of-stock products | 4 |
| Inventory movements | 256 |
| Outbound quantity | 374 |

Main visuals include:

- Products with the highest current stock
- Monthly inbound versus outbound movement
- Inventory movement types
- Products with the largest net quantity change

The product-level movement analysis uses an explicit inactive relationship activation with `USERELATIONSHIP` because the ProductKey relationship in the model is inactive.

### 6. Customer Intelligence / ذكاء العملاء

**Purpose:** provide a behavioral view of the customer base using the RFM segmentation output.

Recorded KPI results:

| KPI | Recorded result |
|---|---:|
| Total customers | 44 |
| Active customers (with purchases) | 43 |
| Champions | 10 |
| Champions' share of customer revenue | 81.3% |
| Largest customer's share of customer revenue | 59.9% |

Main visuals include:

- Customer distribution by segment
- Revenue contribution by segment
- Customer RFM profile table
- Average purchase frequency by segment

A Segment slicer allows users to focus on individual customer groups.

**Important:** the segmentation is based on a short observed transaction window. Labels such as `At Risk` and `Hibernating` are relative RFM behavior labels, not confirmed churn predictions.

---

## Customer Segmentation Results

### RFM Methodology

RFM represents three dimensions of customer purchasing behavior:

- **Recency:** number of days since the customer's most recent valid invoice. Lower recency is better.
- **Frequency:** number of distinct valid customer invoices.
- **Monetary:** sum of invoice `Total` values for the customer, net of discount as represented in the source.

The snapshot date is **11 December 2026**, set one day after the latest included customer invoice date (10 December 2026).

RFM scores were generated using percentile ranking, average ranking for ties, ceiling-based scoring, and clipping to the 1–5 range. Recency scoring was reversed so that more recent customers receive higher scores. Frequency and Monetary use higher-is-better scoring.

The final business segmentation is rule-based. K-Means was evaluated as a comparison, not used as the final segment assignment method.

### Segment Results

| Segment | Customers | Customer share | Revenue | Revenue share |
|---|---:|---:|---:|---:|
| Champions | 10 | 22.73% | 216,570 | 81.27% |
| Loyal Customers | 6 | 13.64% | 21,050 | 7.90% |
| Potential Loyalists | 4 | 9.09% | 6,130 | 2.30% |
| New Customers | 4 | 9.09% | 2,745 | 1.03% |
| Need Attention | 5 | 11.36% | 4,412 | 1.66% |
| At Risk | 5 | 11.36% | 9,870 | 3.70% |
| Hibernating | 9 | 20.45% | 5,705 | 2.14% |
| No Purchases | 1 | 2.27% | 0 | 0.00% |
| **Total** | **44** | **100%** | **266,482** | **100%** |

### Key Customer Findings

- Champions represent 10 of 44 customers (22.73%) and contribute 81.27% of the customer revenue represented in the RFM output.
- The largest customer's revenue represents approximately 59.9% of total customer revenue, indicating high revenue concentration in this dataset.
- 43 customers have purchase history, while one customer has no purchases.
- Champions have an average of 10.7 invoices, compared with 3.0 for Loyal Customers.
- The observed transaction history is short and concentrated in recent dates. Therefore, the segment labels should be used as relative behavioral groupings, not long-term lifecycle or churn conclusions.

---

## Data Model & Important Modeling Decisions

The warehouse follows a dimensional/star-schema-oriented design with shared dimensions and business-process fact tables.

### Important Modeling Rules

**Customer sales filtering**

Customer sales measures must filter the invoice fact to:

```dax
PartyType = "customer"
IsDraft = FALSE()
Status <> "cancelled"
```

This is essential because the invoice fact also contains importer and supplier transactions. Including every invoice party would overstate customer sales.

**Customer segmentation integration**

The `Customer_Segments` table is connected to `DimCustomer` using `CustomerKey` with a one-to-one active relationship. It is not directly related to `FactInvoices`.

Conceptually:

```text
Customer_Segments (1) <-> (1) DimCustomer (1) -> (*) FactInvoices
```

The segmentation table is a snapshot output. Its static RFM metrics do not automatically recalculate when the report's date or branch filters change.

**Inactive product relationship for inventory movements**

The ProductKey relationship from `FactInventoryMovements` to `DimProduct` is inactive due to model ambiguity. Product-level movement measures explicitly activate it when needed:

```dax
صافي تغير الكميات حسب المنتج =
CALCULATE(
    SUM(FactInventoryMovements[QuantityChange]),
    USERELATIONSHIP(
        FactInventoryMovements[ProductKey],
        DimProduct[ProductKey]
    )
)
```

**Polymorphic invoice parties**

Invoice party references are polymorphic. `PartyType` determines whether the source party identifier refers to a customer or a supplier/importer. The model handles these party types explicitly rather than treating the source party field as one conventional foreign key.

---

## Validation Summary

Validation was performed at multiple stages rather than relying only on whether a report visual displayed a value.

| Area | Validation outcome |
|---|---|
| Initial source audit | 25 collections identified; 18 populated; 7 empty |
| Exact source duplicates | 0 exact duplicate rows at initial audit |
| Clean export structure | 29 / 29 checks passed |
| Non-date fields | 255 / 255 checks passed |
| Date fields | 39 / 39 checks passed |
| Timestamp precision | 28 / 28 checks passed |
| Export comparison | 0 row/column/missingness mismatches |
| Warehouse relationships | 41 / 41 validations passed |
| Warehouse orphan keys | 0 |
| Customer invoice join | 171 records retained; 0 unmatched in the validated join |
| RFM output | 44 customer records; 43 with purchases and 1 without |
| RFM independent recomputation | All customer RFM results matched the independent validation |

The project also investigated repeated business-line candidates, invoice and purchase reconciliation, payment records, polymorphic references, and audit/ledger exceptions. Suspicious or ambiguous source records were not silently “fixed” without evidence.

---

## Technology Stack

The project used the following technologies and formats across its workflow:

| Technology / Tool | Role |
|---|---|
| Python | Data inspection, validation, ETL, and customer analysis |
| Pandas | Tabular data processing and analytical transformations |
| Jupyter Notebook | Exploratory and customer segmentation analysis |
| Power BI Desktop | Semantic modeling, DAX measures, and interactive reporting |
| DAX | KPI calculations and analytical measures |
| Power Query | Data loading and report data preparation where configured |
| JSON | Original application backup format |
| CSV | Validated clean dataset exports |
| Parquet | Processed analytical and warehouse datasets |
| Mermaid | Entity relationship diagram documentation |
| PostgreSQL / pgAdmin | Source-system/database context during project investigation |

---

## Repository Structure

The project was organized to keep source inputs, ETL code, processed outputs, warehouse artifacts, reports, and Power BI files separate.

A representative structure is:

```text
abosetta_project/
│
├── data/
│   ├── staging/
│   └── processed/
│
├── etl/
│   └── abosetta_etl.py
│
├── logs/
│
├── notebooks/
│   └── Customer_Segmentation_Analysis.ipynb
│
├── reports/
│   ├── Module_1_Data_Audit_Report.md
│   ├── Module_3_ETL_Pipeline_Report.md
│   └── ...
│
├── warehouse/
│   ├── dimensions/
│   ├── facts/
│   ├── logs/
│   └── reports/
│       ├── AboSetta_Warehouse_ERD_v2_2026-12-16.mmd
│       └── AboSetta_Module_4_Warehouse_Design_Report_v2.md
│
├── power_bi/
│   └── AboSetta_Module_5_KPI_Dashboard.pbix
│
└── README.md
```

> The tree is representative of the documented project organization. Exact local filenames and folders may differ in the final published repository. Do not upload raw or confidential source data unless the internship/company explicitly authorizes it.

---

## How to Use the Project

### Power BI Report

1. Download or clone the repository, subject to the project's data-access restrictions.
2. Open the `.pbix` file in Power BI Desktop.
3. If the report's data sources are stored outside the repository, update the source paths in Power Query to the location of the processed Parquet files.
4. Refresh the model.
5. Review the report pages and use the available slicers to explore the data.

### ETL Pipeline

1. Ensure the required Python environment and dependencies are installed.
2. Place the validated source CSV exports in the expected input/staging location.
3. Review the configured paths in the ETL script.
4. Run the ETL script.
5. Inspect the generated processed outputs, logs, and validation reports.

The exact dependency versions and execution paths should be taken from the final environment/configuration files rather than guessed.

---

## Limitations & Responsible Interpretation

The following limitations materially affect how the results should be interpreted:

1. **Fictional/anonymized data:** the backup uses fictional or modified names and values. Results demonstrate analytical workflow and model behavior, not verified real company performance.
2. **Short transaction history:** valid customer invoices span 2 October 2026 to 10 December 2026, with 26 distinct invoice activity days. This is insufficient for reliable long-term seasonality or robust forecasting.
3. **Unverified currency:** the currency has not been independently confirmed. Monetary values are therefore not labeled as EGP in the report documentation.
4. **Missing invoice-item product keys:** `FactInvoiceItems[ProductKey]` is null for all 2,010 rows. Product-level invoice analysis relies on the available product-name field rather than a reliable product-key relationship.
5. **Incomplete branch coverage:** branch references are not populated for all relevant records. In particular, `FactInventoryMovements[BranchKey]` is null for all 256 movement records, so a branch slicer cannot be expected to filter those movement visuals.
6. **Incomplete salesperson references:** only 5 of 404 invoice records have a populated sales key. Comprehensive salesperson ranking is not supported.
7. **Expense categorization:** the expense fact contains reason narratives rather than a dependable standardized expense category.
8. **Cost-price limitations:** product cost prices are zero in the available dimension data. Reliable gross profit, margin, and inventory valuation should not be inferred from these fields.
9. **Inventory snapshot behavior:** current stock is a snapshot measure and should not be interpreted as a historical stock balance controlled by the report's date slicer.
10. **RFM interpretation:** the RFM snapshot is based on a short and recent activity window. `At Risk` and `Hibernating` are relative rule-based segments, not confirmed churn labels or predictive churn probabilities.
11. **RFM scoring distribution:** percentile-based scoring with ties does not guarantee that all five score values will be assigned. The resulting scores should not be described as evenly sized quintiles.
12. **Static segmentation snapshot:** customer RFM attributes are stored as a snapshot and do not dynamically recalculate with date or branch slicers.

These limitations are part of the analytical documentation and help prevent unsupported business conclusions.

---

## Potential Future Improvements

If a larger and more complete real dataset becomes available, the project could be extended through:

- Longer-term sales and demand forecasting using a sufficiently long historical period.
- Product-level demand analysis after reliable product identifiers are available on invoice lines.
- More complete branch and salesperson performance analysis after source references are populated consistently.
- Profitability and margin analysis after validated product cost data becomes available.
- Customer retention and churn modeling using a longer observation window and verified customer outcomes.
- More detailed supplier performance analysis with complete payment and due-date information.
- Automated refresh and deployment workflows for the reporting layer.

These are possible future extensions, not claims about functionality already implemented.

---

## Project Status

**Completed through Module 6 — Customer Segmentation & Behavior.**

The delivered scope includes source auditing, data-quality validation, ETL automation, dimensional warehouse design, Power BI reporting, and RFM-based customer segmentation.

The optional Sales Planning / What-if page was discussed as a possible extension but is not included in the completed six-page report described here.

---

*Developed as part of the HVIA Internship — AboSetta Data Analytics & Business Intelligence Project.*
