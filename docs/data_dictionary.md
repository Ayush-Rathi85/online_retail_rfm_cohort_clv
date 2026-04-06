# Data Dictionary — Customer Retention, CLV & Churn Economics

## Part A: UCI Online Retail II (`online_retail_II.xlsx`, 1,067,371 raw rows)
| Column | Type | Description |
|---|---|---|
| `Invoice` | string | 6-digit transaction ID; prefix `C` indicates cancellation (excluded from net sales) |
| `StockCode`, `Description` | string | Product SKU and name (non-merchandise codes `POST`, `DOT`, `M`, `BANK CHARGES` excluded) |
| `Quantity`, `Price` | int/float | Units and unit price in GBP (strictly positive after cleaning) |
| `InvoiceDate` | datetime | Transaction timestamp (Dec 2009 – Dec 2011) |
| `Customer ID` | string | Unique wholesale/retail buyer ID (nulls dropped for customer-level RFM/CLV) |

## Part B: IBM Telco Customer Churn (`telco_churn.csv`, 7,043 customers)
| Column | Type | Description |
|---|---|---|
| `customerID` | string | Unique subscriber identifier |
| `tenure` | int | Months with provider (`0` for 11 brand-new subscribers with blank `TotalCharges`, imputed to `0.0`) |
| `Contract`, `InternetService`, `PaymentMethod` | string | Service contract tier, broadband type, and billing method |
| `MonthlyCharges`, `TotalCharges` | float | Monthly recurring charge (USD) and cumulative billed total |
| `Churn` | string | Target (`Yes`/`No`; overall churn rate 26.54%) |
