# Amazon India Sales Dashboard

**Student:** Sneha Khadke | **Tool used:** Python, Streamlit, Pandas and Plotly

## 1. Project overview

The Amazon India Sales Dashboard is an interactive business intelligence dashboard built to help a manager quickly understand sales, profitability, orders, products, customer order status, payment methods, fulfilment performance and geographic performance. It presents key performance indicators (KPIs), interactive charts and tables, and business insights in one place so that users can identify strong-performing areas and areas that may need attention.

## 2. Dataset

The dashboard uses the cleaned Amazon India sales dataset, `amazon_cleaned.csv`.

- **Records:** 10,000 rows
- **Columns:** 13
- **Date range:** 1 January 2024 to 30 August 2026
- **Categories:** 5
- **Products:** 50
- **States:** 10
- **Order statuses:** Delivered, Shipped, Cancelled and Returned

The dataset includes order ID and date, category, product, quantity, unit price, discount percentage, total sales in INR, profit in INR, payment method, fulfilment type, order status and shipping state.

## 3. Data preparation

The cleaned CSV file is loaded into the dashboard using Pandas. The following checks and preparation steps are applied:

- `Order_Date` is converted to a date/datetime value for date-based analysis.
- Sales, profit and quantity fields are treated as numeric values for calculations.
- Rows with missing values in the required sales, profit or quantity fields are excluded from the KPI calculations.
- The supplied cleaned dataset contains **0 missing values** and **0 duplicate rows**.
- The dataset contains 10,000 unique order IDs.

**Order-status treatment:** The dashboard analyses Delivered, Shipped, Cancelled and Returned records in the order-status section. The overall sales, profit, order and quantity KPIs are calculated from the filtered dataset without excluding records by order status. Therefore, cancelled and returned records are not separately removed from those overall KPI calculations.

## 4. KPI definitions

The dashboard provides the following headline KPIs. The formulas make the calculations transparent and allow a reviewer to check the results against the dataset.

| KPI | Definition |
|---|---|
| Total Sales | Sum of `Total_Sales_INR` |
| Total Profit | Sum of `Profit_INR` |
| Total Orders | Count of unique `Order_ID` values |
| Total Units Sold | Sum of `Quantity` |
| Average Order Value (AOV) | Total Sales ÷ Total Orders |
| Profit Margin (%) | (Total Profit ÷ Total Sales) × 100 |

**Results for the full dataset:**

| KPI | Result |
|---|---:|
| Total Sales | ₹15,57,89,893.89 (approximately ₹15.58 Cr) |
| Total Profit | ₹3,31,67,008.49 (approximately ₹3.32 Cr) |
| Total Orders | 10,000 |
| Total Units Sold | 24,926 |
| Average Order Value | ₹15,578.99 |
| Profit Margin | 21.29% |

The dashboard's sidebar filters allow users to view results for a selected date range, product category and shipping state. When filters are applied, the displayed KPIs and analyses reflect the selected records.

## 5. Dashboard preview and features

The dashboard includes:

- **KPI cards:** Total Sales, Total Profit, Total Orders, Total Units Sold, Average Order Value and Profit Margin.
- **Interactive filters:** Date range, category and shipping state.
- **Sales and profit trend:** Monthly sales and profit analysis.
- **Product and category analysis:** Category-wise sales and profit, plus the top 10 products by sales.
- **Order-status analysis:** Order distribution across delivered, shipped, cancelled and returned statuses.
- **Payment analysis:** Payment-method distribution and sales by payment method.
- **Fulfilment analysis:** Fulfilment distribution and sales/profit comparison by fulfilment type.
- **Geographic analysis:** State-wise sales and profit, including the top 10 states by sales.
- **Business insights:** Automatically generated observations and management recommendations based on the selected data.
- **Downloads:** Export options provided in the dashboard for reports/data.
- **Live exchange-rate section:** A REST API request to the Frankfurter API retrieves the USD-to-INR exchange rate. The result is cached for one hour. This is a supplementary live currency reference; it does not convert or alter the historical INR sales in the dataset.

The full-page dashboard preview is saved at `screenshots/dashboard.png`. The dashboard PDF export is saved at `screenshots/dashboard.pdf`.

![Amazon India Sales Dashboard preview](screenshots/dashboard.png)

## 6. Three key findings

1. **Electronics & Mobiles is the leading sales category.** It generated approximately **₹12.36 Cr**, or **79.32% of total sales**, and approximately **₹2.63 Cr in profit**. This shows that the business is strongly dependent on this category for its sales and profit contribution.

2. **Maharashtra is the top state by sales.** It generated approximately **₹2.96 Cr in sales** and **₹63.02 lakh in profit** from **1,840 orders**. Maharashtra is the strongest geographic market in this dataset, while other states can be compared to identify opportunities for growth.

3. **Most orders are delivered, but returns and cancellations still need attention.** The dataset records **8,147 delivered orders (81.47%)**, **485 returned orders (4.85%)** and **500 cancelled orders (5.00%)**. Returns and cancellations together account for 9.85% of all orders, so monitoring these outcomes may help improve customer experience and operational performance.

## 7. Two business recommendations

1. **Protect and grow the Electronics & Mobiles category.** Maintain availability of its best-selling products, monitor stock levels and supplier performance, and review product-level profit margins before planning promotions. Because this category contributes about 79.32% of sales, the business should also monitor concentration risk and develop other categories to create a more balanced sales mix.

2. **Investigate returns and cancellations.** Review return reasons, product quality, listing accuracy, delivery experience and cancellation patterns by category, product, state and fulfilment method. Use these findings to address recurring issues and track whether the return and cancellation rates improve over time.

## 8. How to use the dashboard

The dashboard's sidebar filters allow users to select a date range, one or more product categories and one or more shipping states. The displayed KPIs, charts, tables and business insights update to reflect the selected records.

### How to run the project

### Requirements

- Python 3.12 or a compatible Python 3 version
- pip
- The project files, including `app.py` and `data/amazon_cleaned.csv`

### Installation and setup

1. Clone or download the project repository and open its folder in VS Code.
2. Open the terminal in the project folder.
3. Create and activate a virtual environment.

   **Windows PowerShell:**

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

4. Install the project dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Confirm that `amazon_cleaned.csv` is located in the `data` folder.
6. Start the Streamlit application:

   ```bash
   streamlit run app.py
   ```

7. Open the local URL displayed in the terminal (usually `http://localhost:8501`) in a web browser.

### Project structure

```text
Amazon-India-Sales-Dashboard/
│
├── app.py
├── screenshot.py
├── requirements.txt
├── README.md
│
├── data/
│   └── amazon_cleaned.csv
│
└── screenshots/
    ├── dashboard.png
    └── dashboard.pdf
```

The exact filenames or additional folders may differ slightly in the submitted project. Keep the CSV in the location referenced by `app.py`.

## 9. Limitations

- The dashboard is based on the supplied dataset and does not automatically receive new Amazon order or transaction records.
- The USD-to-INR exchange rate depends on the availability of the external Frankfurter API and an internet connection. If the API is unavailable, the live exchange-rate value may not load.
- The dashboard reports the fields and values present in the dataset. It does not independently verify transactions, customer details, refund amounts or the reasons behind returns and cancellations.
- Overall headline KPIs include all records remaining after the dashboard filters; they are not restricted to delivered orders only. Interpret sales and profit with this treatment in mind.
- The dashboard is intended for analysis and decision support. Business recommendations should be reviewed alongside operational context before action is taken.

---

**Developed by:** Sneha Khadke  
**Project:** Amazon India Sales Dashboard
