import streamlit as st
import pandas as pd
import plotly.express as px
import requests


# ---------------------------------
# GLOBAL PLOTLY CHART STYLING
# ---------------------------------

px.defaults.template = "plotly_white"

px.defaults.color_discrete_sequence = [
    "#1565C0",
    "#00A6A6",
    "#F4A261",
    "#7B61A8",
    "#E76F51",
    "#2A9D8F",
    "#E9C46A"
]

# ---------------------------------
# 1. PAGE CONFIGURATION
# ---------------------------------

st.set_page_config(
    page_title="Amazon India Dashboard",
    page_icon="📊",
    layout="wide"
)

# ---------------------------------
# PROFESSIONAL DASHBOARD STYLING
# ---------------------------------

st.markdown("""
<style>

/* Main Dashboard Background */
.stApp {
    background-color: #F5F7FA;
}

/* Main Title */
h1 {
    color: #172B4D;
    font-weight: 800;
}

/* Section Headings */
h2, h3 {
    color: #243B53;
    font-weight: 700;
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background-color: #EAF0F6;
}

/* KPI Metric Cards */
div[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #DCE3EA;
    padding: 18px;
    border-radius: 12px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.05);
}

/* Metric Labels */
div[data-testid="stMetricLabel"] {
    color: #526579;
    font-weight: 600;
}

/* Metric Values */
div[data-testid="stMetricValue"] {
    color: #1565C0;
    font-weight: 700;
}

/* Download Buttons */
.stDownloadButton button {
    background-color: #1565C0;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 20px;
    font-weight: 600;
}

/* Download Button Hover */
.stDownloadButton button:hover {
    background-color: #0D47A1;
    color: white;
}

/* Dataframe Styling */
div[data-testid="stDataFrame"] {
    border: 1px solid #DCE3EA;
    border-radius: 10px;
}

/* Divider */
hr {
    border-color: #DCE3EA;
}

/* Reduce vertical spacing between dashboard elements */
div[data-testid="stVerticalBlock"] {
    gap: 0.8rem;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------------
# 2. DASHBOARD TITLE
# ---------------------------------

st.title("📊 AMAZON INDIA DASHBOARD")
st.subheader("Overall Sales & Profit Performance")

st.markdown("---")

# ---------------------------------
# 3. LOAD DATASET
# ---------------------------------

@st.cache_data
def load_data():
    df = pd.read_csv("data/amazon_cleaned.csv")

    df["Order_Date"] = pd.to_datetime(
        df["Order_Date"], errors="coerce"
    )

    return df

df = load_data()

# ---------------------------------
# 4. DATA PREPARATION
# ---------------------------------

df["Total_Sales_INR"] = pd.to_numeric(
    df["Total_Sales_INR"], errors="coerce"
)

df["Profit_INR"] = pd.to_numeric(
    df["Profit_INR"], errors="coerce"
)

df["Quantity"] = pd.to_numeric(
    df["Quantity"], errors="coerce"
)

##---------------------------------

#DATA QUALITY CHECKS

##---------------------------------

st.header("Data Quality & Validation")

# Missing values

missing_values = df.isnull().sum()

# Duplicate complete rows

duplicate_rows = df.duplicated().sum()

# Invalid dates after date conversion

invalid_dates = df["Order_Date"].isnull().sum()

# Data quality summary

col1, col2, col3 = st.columns(3)

col1.metric(
"Missing Values",
f"{missing_values.sum():,}"
)

col2.metric(
"Duplicate Rows",
f"{duplicate_rows:,}"
)

col3.metric(
"Invalid Dates",
f"{invalid_dates:,}"
)

# Missing Values Report

st.subheader("Missing Values by Column")

missing_report = missing_values[
missing_values > 0
].reset_index()

missing_report.columns = [
"Column Name",
"Missing Count"
]

if not missing_report.empty:
   st.dataframe(
      missing_report,
      use_container_width=True
   )
else:
   st.success("No missing values found!")

# Duplicate Records

st.subheader("Duplicate Record Check")

if duplicate_rows > 0:
   st.warning(
     f"{duplicate_rows} duplicate rows detected."
   )
else:
   st.success("No duplicate rows found!")

# Data Types

st.subheader("Dataset Data Types")

st.dataframe(
df.dtypes.astype(str).reset_index().rename(
columns={
"index": "Column Name",
0: "Data Type"
}
),
use_container_width=True
)
# ---------------------------------
# ORDER ID STATUS VALIDATION
# ---------------------------------

st.subheader("Order ID Status Validation")

order_status_check = (
    df.groupby("Order_ID")["Order_Status"]
    .nunique()
)

multiple_status_orders = (
    order_status_check > 1
).sum()

col1, col2 = st.columns(2)

col1.metric(
    "Unique Order IDs",
    f"{df['Order_ID'].nunique():,}"
)

col2.metric(
    "Orders with Multiple Statuses",
    f"{multiple_status_orders:,}"
)

if multiple_status_orders == 0:
    st.success(
        "Each order has only one status. "
        "Order status calculations are consistent."
    )
else:
    st.warning(
        f"{multiple_status_orders} orders have "
        "multiple statuses. Please investigate."
    )

df = df.dropna(
    subset=["Order_Date", "Total_Sales_INR",
            "Profit_INR", "Quantity"]
)

# ---------------------------------
# INTERACTIVE SIDEBAR FILTERS
# ---------------------------------

st.sidebar.title("Amazon India Filters")

# Keep original dataset
all_df = df.copy()

# Date Filter
st.sidebar.subheader("Select Date Range")

min_date = all_df["Order_Date"].min().date()
max_date = all_df["Order_Date"].max().date()

date_range = st.sidebar.date_input(
    "Choose dates",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Category Filter
st.sidebar.subheader("Select Category")

categories = sorted(
    all_df["Category"].dropna().unique()
)

selected_categories = st.sidebar.multiselect(
    "Product Category",
    categories,
    default=categories
)

# State Filter
st.sidebar.subheader("Select State")

states = sorted(
    all_df["Ship_State"].dropna().unique()
)

selected_states = st.sidebar.multiselect(
    "Indian State",
    states,
    default=states
)

# Apply Filters
if len(date_range) == 2:
    start_date, end_date = date_range

    df = all_df[
        (all_df["Order_Date"].dt.date >= start_date) &
        (all_df["Order_Date"].dt.date <= end_date) &
        (all_df["Category"].isin(selected_categories)) &
        (all_df["Ship_State"].isin(selected_states))
    ].copy()
else:
    df = all_df.iloc[0:0].copy()

st.sidebar.success("Filters Applied")

st.sidebar.write(
    f"Records Selected: {len(df):,}"
)

# ---------------------------------
# 17. FILTERED DATASET DOWNLOAD
# ---------------------------------

st.markdown("---")

st.header("Download Filtered Dataset")

st.write(
    "Download the dataset based on your "
    "selected date, category and state filters."
)

# Convert filtered dataset to CSV
csv_data = df.to_csv(index=False).encode("utf-8")

# Download button
st.download_button(
    label="📥 Download Filtered Dataset (CSV)",
    data=csv_data,
    file_name="amazon_india_filtered_data.csv",
    mime="text/csv",
    disabled=df.empty
)

st.info(
    f"Total records available for download: {len(df):,}"
)

# ---------------------------------
# 18. EXCEL DATASET DOWNLOAD
# ---------------------------------

st.subheader("Download Dataset in Excel Format")

import io

excel_buffer = io.BytesIO()

with pd.ExcelWriter(
    excel_buffer,
    engine="openpyxl"
) as writer:

    df.to_excel(
        writer,
        index=False,
        sheet_name="Amazon Sales Data"
    )

st.download_button(
    label="📥 Download Filtered Dataset (Excel)",
    data=excel_buffer.getvalue(),
    file_name="amazon_india_filtered_data.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    disabled=df.empty
)

# ---------------------------------
# 5. CALCULATE KPIs
# ---------------------------------

total_sales = df["Total_Sales_INR"].sum()

total_profit = df["Profit_INR"].sum()

total_orders = df["Order_ID"].nunique()

total_units = df["Quantity"].sum()

average_order_value = total_sales / total_orders if total_orders else 0

profit_margin = (
    total_profit / total_sales * 100
    if total_sales else 0
)

# ---------------------------------
# 6. DISPLAY KPI CARDS
# ---------------------------------

st.subheader("Business Performance Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Sales",
    f"₹{total_sales / 10000000:.2f} Cr"
)

col2.metric(
    "Total Profit",
    f"₹{total_profit:,.2f}"
)

col3.metric(
    "Total Orders",
    f"{total_orders:,}"
)

col4, col5, col6 = st.columns(3)

col4.metric(
    "Total Units Sold",
    f"{total_units:,.0f}"
)

col5.metric(
    "Average Order Value",
    f"₹{average_order_value:,.2f}"
)

col6.metric(
    "Profit Margin",
    f"{profit_margin:.2f}%"
)

st.markdown("---")

# ---------------------------------
# LIVE REST API - USD TO INR
# ---------------------------------

st.markdown("---")

st.header("Live Currency Exchange Rate")

@st.cache_data(ttl=3600)
def get_exchange_rate():

    url = "https://api.frankfurter.dev/v2/rate/USD/INR"

    response = requests.get(url, timeout=15)

    response.raise_for_status()

    data = response.json()

    return data["rate"], data["date"]


try:

    exchange_rate, rate_date = get_exchange_rate()

    col1, col2 = st.columns(2)

    col1.metric(
        "USD to INR Exchange Rate",
        f"₹{exchange_rate:.2f}"
    )

    col2.metric(
        "Rate Published Date",
        rate_date
    )

    st.caption(
        "Source: Frankfurter Exchange Rate API"
    )

except requests.exceptions.RequestException as e:

    st.warning(
        f"Unable to fetch live exchange rate: {e}"
    )

except (KeyError, ValueError):

    st.warning(
        "Invalid exchange rate data received from API."
    )

# ---------------------------------
# 7. MONTHLY SALES AND PROFIT TREND
# ---------------------------------

st.subheader("Monthly Sales & Profit Trend")

import plotly.graph_objects as go

df["Month"] = df["Order_Date"].dt.to_period("M").astype(str)

monthly_data = df.groupby("Month").agg(
    Total_Sales=("Total_Sales_INR", "sum"),
    Total_Profit=("Profit_INR", "sum")
).reset_index()

fig = go.Figure()

# Sales line
fig.add_trace(go.Scatter(
    x=monthly_data["Month"],
    y=monthly_data["Total_Sales"],
    name="Total Sales",
    mode="lines+markers",
    yaxis="y"
))

# Profit line
fig.add_trace(go.Scatter(
    x=monthly_data["Month"],
    y=monthly_data["Total_Profit"],
    name="Total Profit",
    mode="lines+markers",
    yaxis="y2"
))

fig.update_layout(
    title="Monthly Sales and Profit Analysis",
    xaxis_title="Month",
    yaxis=dict(
        title="Total Sales (INR)"
    ),
    yaxis2=dict(
        title="Total Profit (INR)",
        overlaying="y",
        side="right"
    ),
    hovermode="x unified",
    height=500
)

st.plotly_chart(fig, use_container_width=True)


# ---------------------------------
# 8. DATASET PREVIEW
# ---------------------------------

st.subheader("Dataset Preview")

st.dataframe(df.head(10), use_container_width=True)

st.success("Amazon India Dashboard loaded successfully!")

# ---------------------------------
# 9. PRODUCT & CATEGORY ANALYSIS
# ---------------------------------

st.markdown("---")

st.header("Product & Category Performance")

st.write(
    "Analyze sales and profit generated "
    "by different product categories."
)

# Category-wise Sales
category_sales = df.groupby("Category")[
    "Total_Sales_INR"
].sum().reset_index()

category_sales = category_sales.sort_values(
    by="Total_Sales_INR",
    ascending=False
)

fig_category = px.bar(
    category_sales,
    x="Category",
    y="Total_Sales_INR",
    title="Category-wise Sales Performance",
    color="Category",
    text_auto=".2s"
)

fig_category.update_layout(
    xaxis_title="Product Category",
    yaxis_title="Total Sales (INR)"
)

# Category-wise Profit
category_profit = df.groupby("Category")[
    "Profit_INR"
].sum().reset_index()

category_profit = category_profit.sort_values(
    by="Profit_INR",
    ascending=False
)

fig_profit = px.bar(
    category_profit,
    x="Category",
    y="Profit_INR",
    title="Category-wise Profit Analysis",
    color="Category",
    text_auto=".2s"
)

# Display both charts side by side
col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(
        fig_category,
        use_container_width=True
    )

with col2:
    st.plotly_chart(
        fig_profit,
        use_container_width=True
    )

# Top 10 Products
top_products = df.groupby("Product").agg(
    Total_Sales=("Total_Sales_INR", "sum")
).reset_index()

top_products = top_products.sort_values(
    by="Total_Sales",
    ascending=False
).head(10)

fig_products = px.bar(
    top_products,
    x="Total_Sales",
    y="Product",
    orientation="h",
    title="Top 10 Products by Sales",
    text_auto=".2s"
)

fig_products.update_layout(
    yaxis={"categoryorder": "total ascending"},
    xaxis_title="Total Sales (INR)",
    yaxis_title="Product"
)

st.plotly_chart(
    fig_products,
    use_container_width=True
)

st.success("Product & Category Analysis completed!")


# ---------------------------------
# 10. ORDER STATUS ANALYSIS
# ---------------------------------

st.markdown("---")

st.header("Order Status Analysis")

st.write(
    "Understand delivered, shipped, cancelled "
    "and returned orders."
)

# Clean order status values
df["Order_Status"] = (
    df["Order_Status"].astype(str).str.strip()
)

# Count unique orders by status
order_status = df.groupby("Order_Status").agg(
    Total_Orders=("Order_ID", "nunique")
).reset_index()

# Calculate order percentages
total_status_orders = order_status["Total_Orders"].sum()

order_status["Percentage"] = (
    order_status["Total_Orders"]
    / total_status_orders * 100
    if total_status_orders else 0
)

# Calculate individual status counts
status_counts = (
    df.groupby(
        df["Order_Status"].str.lower()
    )["Order_ID"].nunique()
)

total_orders_status = df["Order_ID"].nunique()

cancelled_orders = status_counts.get("cancelled", 0)
returned_orders = status_counts.get("returned", 0)
delivered_orders = status_counts.get("delivered", 0)
shipped_orders = status_counts.get("shipped", 0)

# Calculate cancellation rate
cancellation_rate = (
    cancelled_orders / total_orders_status * 100
    if total_orders_status else 0
)

# Calculate return rate
return_rate = (
    returned_orders / total_orders_status * 100
    if total_orders_status else 0
)

# Display Order Status KPIs
st.subheader("Order Status KPIs")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Delivered Orders",
    f"{delivered_orders:,}"
)

col2.metric(
    "Shipped Orders",
    f"{shipped_orders:,}"
)

col3.metric(
    "Cancellation Rate",
    f"{cancellation_rate:.2f}%"
)

col4.metric(
    "Return Rate",
    f"{return_rate:.2f}%"
)

# Order Status Pie Chart
fig_status = px.pie(
    order_status,
    names="Order_Status",
    values="Total_Orders",
    title="Customer Order Status Distribution",
    hole=0.4
)

# Display Order Status Chart and Summary Side by Side

col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(
        fig_status,
        use_container_width=True
    )

with col2:
    st.subheader("Order Status Summary")

    st.dataframe(
        order_status,
        use_container_width=True,
        hide_index=True
    )

st.success(
    "Order Status Analysis completed successfully!"
)

# ---------------------------------
# 11. PAYMENT METHOD ANALYSIS
# ---------------------------------

st.markdown("---")

st.header("Payment Method Analysis")

st.write(
    "Analyze customer payment preferences "
    "and payment method-wise sales performance."
)

# Payment Method Order Count
payment_orders = df.groupby("Payment_Method").agg(
    Total_Orders=("Order_ID", "nunique")
).reset_index()

# Donut Chart
fig_payment = px.pie(
    payment_orders,
    names="Payment_Method",
    values="Total_Orders",
    title="Payment Method Distribution",
    hole=0.4
)

# Payment Method-wise Sales
payment_sales = df.groupby("Payment_Method").agg(
    Total_Sales=("Total_Sales_INR", "sum")
).reset_index()

fig_payment_sales = px.bar(
    payment_sales,
    x="Payment_Method",
    y="Total_Sales",
    color="Payment_Method",
    title="Payment Method-wise Sales",
    text_auto=".2s"
)

# Display both charts side by side
col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(
        fig_payment,
        use_container_width=True
    )

with col2:
    st.plotly_chart(
        fig_payment_sales,
        use_container_width=True
    )

# Payment Summary Table
st.subheader("Payment Method Summary")

payment_summary = payment_orders.merge(
    payment_sales,
    on="Payment_Method"
)

st.dataframe(
    payment_summary,
    use_container_width=True,
    hide_index=True
)

st.success("Payment Method Analysis completed!")

# ---------------------------------
# 12. FULFILMENT PERFORMANCE
# ---------------------------------

st.markdown("---")

st.header("Fulfilment Performance Analysis")

st.write(
    "Compare Amazon FBA and Seller Flex "
    "performance across orders, sales and profit."
)

# Fulfilment-wise Order Count
fulfilment_orders = df.groupby("Fulfillment").agg(
    Total_Orders=("Order_ID", "nunique")
).reset_index()

# Fulfilment Distribution Donut Chart
fig_fulfilment = px.pie(
    fulfilment_orders,
    names="Fulfillment",
    values="Total_Orders",
    title="Fulfilment-wise Order Distribution",
    hole=0.4
)

# Fulfilment-wise Sales and Profit
fulfilment_performance = df.groupby("Fulfillment").agg(
    Total_Sales=("Total_Sales_INR", "sum"),
    Total_Profit=("Profit_INR", "sum"),
    Total_Orders=("Order_ID", "nunique")
).reset_index()

fig_fulfilment_sales = px.bar(
    fulfilment_performance,
    x="Fulfillment",
    y=["Total_Sales", "Total_Profit"],
    barmode="group",
    title="Fulfilment-wise Sales and Profit Comparison",
    labels={
        "value": "Amount (INR)",
        "variable": "Performance Metric",
        "Fulfillment": "Fulfilment Method"
    }
)

# Display Charts Side by Side
col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(
        fig_fulfilment,
        use_container_width=True
    )

with col2:
    st.plotly_chart(
        fig_fulfilment_sales,
        use_container_width=True
    )

# Fulfilment Summary Table
st.subheader("Fulfilment Performance Summary")

st.dataframe(
    fulfilment_performance,
    use_container_width=True,
    hide_index=True
)

st.success("Fulfilment Analysis completed!")

# ---------------------------------
# 13. GEOGRAPHIC PERFORMANCE
# ---------------------------------

st.markdown("---")

st.header("Geographic Performance Analysis")

st.write(
    "Analyze sales and profit performance "
    "across different Indian states."
)

# State-wise Sales and Profit
state_performance = df.groupby("Ship_State").agg(
    Total_Sales=("Total_Sales_INR", "sum"),
    Total_Profit=("Profit_INR", "sum"),
    Total_Orders=("Order_ID", "nunique")
).reset_index()

state_performance = state_performance.sort_values(
    by="Total_Sales",
    ascending=False
).reset_index(drop=True)

state_performance.index = range(
    1, len(state_performance) + 1
)

# State-wise Sales Chart
fig_state_sales = px.bar(
    state_performance,
    x="Ship_State",
    y="Total_Sales",
    title="State-wise Sales Performance",
    text_auto=".2s",
    color_discrete_sequence=["#1565C0"]
)

fig_state_sales.update_layout(
    xaxis_title="Indian States",
    yaxis_title="Total Sales (INR)",
    xaxis_tickangle=-45
)

# State-wise Profit Chart
fig_state_profit = px.bar(
    state_performance,
    x="Ship_State",
    y="Total_Profit",
    title="State-wise Profit Performance",
    text_auto=".2s",
    color_discrete_sequence=["#00A6A6"]
)

fig_state_profit.update_layout(
    xaxis_title="Indian States",
    yaxis_title="Total Profit (INR)",
    xaxis_tickangle=-45
)

# Display Sales and Profit Side by Side
col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(
        fig_state_sales,
        use_container_width=True
    )

with col2:
    st.plotly_chart(
        fig_state_profit,
        use_container_width=True
    )

# Top 10 States
top_states = state_performance.head(10)

fig_top_states = px.bar(
    top_states,
    x="Total_Sales",
    y="Ship_State",
    orientation="h",
    title="Top 10 States by Sales",
    text_auto=".2s"
)

fig_top_states.update_layout(
    yaxis={"categoryorder": "total ascending"},
    xaxis_title="Total Sales (INR)",
    yaxis_title="State"
)

st.plotly_chart(
    fig_top_states,
    use_container_width=True
)

# Summary Table
st.subheader("State-wise Performance Summary")

st.dataframe(
    state_performance,
    use_container_width=True,
    hide_index=True
)

# Download State-wise Performance Report
st.download_button(
    label="Download State-wise Report",
    data=state_performance.to_csv(
        index=False
    ).encode("utf-8"),
    file_name="state_wise_performance.csv",
    mime="text/csv"
)

st.success("Geographic Performance Analysis completed!")


# ---------------------------------
# 14. BUSINESS INSIGHTS & RECOMMENDATIONS
# ---------------------------------

st.markdown("---")

st.header("Business Insights & Recommendations")

st.write(
    "Automatically generated insights based "
    "on the selected dashboard filters."
)

if not df.empty:

    # Highest Sales Category
    best_category = (
        df.groupby("Category")["Total_Sales_INR"]
        .sum()
        .idxmax()
    )

    # Highest Profit Category
    profitable_category = (
        df.groupby("Category")["Profit_INR"]
        .sum()
        .idxmax()
    )

    # Top State
    best_state = (
        df.groupby("Ship_State")["Total_Sales_INR"]
        .sum()
        .idxmax()
    )

    # Popular Payment Method
    popular_payment = (
        df.groupby("Payment_Method")["Order_ID"]
        .nunique()
        .idxmax()
    )

    st.subheader("Key Business Insights")

    col1, col2 = st.columns(2)

    col1.info(
        f"🏆 Highest Sales Category: {best_category}"
    )

    col2.success(
        f"💰 Most Profitable Category: {profitable_category}"
    )

    col3, col4 = st.columns(2)

    col3.info(
        f"📍 Top Performing State: {best_state}"
    )

    col4.success(
        f"💳 Most Popular Payment Method: {popular_payment}"
    )

    st.subheader("Business Performance Summary")

    st.write(
        f"""
        - Total Sales: ₹{total_sales:,.2f}
        - Total Profit: ₹{total_profit:,.2f}
        - Total Orders: {total_orders:,}
        - Profit Margin: {profit_margin:.2f}%
        """
    )

else:
    st.warning(
        "No data available for the selected filters."
    )

 # ---------------------------------
# 15. ADVANCED BUSINESS RECOMMENDATIONS
# ---------------------------------

st.markdown("---")

st.header("Advanced Business Recommendations")

if not df.empty:

    # Category-wise Profit Margin
    category_analysis = df.groupby("Category").agg(
        Sales=("Total_Sales_INR", "sum"),
        Profit=("Profit_INR", "sum")
    ).reset_index()

    category_analysis["Profit_Margin"] = (
        category_analysis["Profit"]
        / category_analysis["Sales"].replace(0, float("nan"))
    ) * 100

    category_analysis = category_analysis.dropna(
        subset=["Profit_Margin"]
    )

    # State-wise Profit Margin
    state_analysis = df.groupby("Ship_State").agg(
        Sales=("Total_Sales_INR", "sum"),
        Profit=("Profit_INR", "sum")
    ).reset_index()

    state_analysis["Profit_Margin"] = (
        state_analysis["Profit"]
        / state_analysis["Sales"].replace(0, float("nan"))
    ) * 100

    state_analysis = state_analysis.dropna(
        subset=["Profit_Margin"]
    )

    # Display Analysis
    if not category_analysis.empty:

        lowest_category = category_analysis.loc[
            category_analysis["Profit_Margin"].idxmin()
        ]

        st.subheader("Category Requiring Attention")

        st.warning(
            f"Lowest Profit Margin Category: "
            f"{lowest_category['Category']} "
            f"({lowest_category['Profit_Margin']:.2f}%)"
        )

        if lowest_category["Profit"] < 0:
            st.error(
                "This category is generating a loss. "
                "Management should review its costs and pricing."
            )
        else:
            st.info(
                "Review pricing, operating costs and "
                "product profitability in this category."
            )

    if not state_analysis.empty:

        lowest_state = state_analysis.loc[
            state_analysis["Profit_Margin"].idxmin()
        ]

        st.subheader("Geographic Area Requiring Attention")

        st.warning(
            f"Lowest Profit Margin State: "
            f"{lowest_state['Ship_State']} "
            f"({lowest_state['Profit_Margin']:.2f}%)"
        )

        if lowest_state["Profit"] < 0:
            st.error(
                "This state is generating negative profit. "
                "Review fulfilment and operating costs."
            )
        else:
            st.info(
                "Explore opportunities to improve "
                "profitability in this state."
            )

    # Overall Business Risk
    st.subheader("Business Risk Analysis")

    if total_profit < 0:
        st.error(
            "Business Alert: Overall business is operating "
            "at a loss. Immediate financial review is recommended."
        )
    elif profit_margin < 10:
        st.warning(
            "Business Alert: Profit margin is below 10%. "
            "Review expenses and pricing strategies."
        )
    else:
        st.success(
            "Business Alert: Overall profit margin is "
            "above 10%."
        )

else:
    st.warning("No data available for business recommendations.")

st.success("Advanced Business Recommendations completed!")  

# ---------------------------------
# 16. MANAGEMENT RECOMMENDATIONS
# ---------------------------------

st.markdown("---")

st.header("Management Recommendations")

st.write(
    "Suggested business actions based on "
    "the current dashboard analysis."
)

if not df.empty:

    recommendations = []

    # Category Recommendation
    if not category_analysis.empty:
        recommendations.append(
            f"Review pricing and operating costs "
            f"for {lowest_category['Category']} "
            f"to improve its profit margin."
        )

    # State Recommendation
    if not state_analysis.empty:
        recommendations.append(
            f"Analyze fulfilment and operating costs "
            f"in {lowest_state['Ship_State']} "
            f"to improve regional profitability."
        )

    # Overall Profitability
    if profit_margin < 10:
        recommendations.append(
            "Review overall pricing and expenses "
            "because the profit margin is below 10%."
        )
    else:
        recommendations.append(
            "Maintain profitability while exploring "
            "opportunities for sustainable sales growth."
        )

    # Display Recommendations
    for i, recommendation in enumerate(
        recommendations, start=1
    ):
        st.info(f"{i}. {recommendation}")

else:
    st.warning(
        "No data available to generate recommendations."
    )

st.success("Management Recommendations completed!")

# ---------------------------------
# 19. MANAGEMENT SUMMARY REPORT
# ---------------------------------

st.markdown("---")

st.header("Management Summary Report")

st.write(
    "Overall business performance summary "
    "for management review."
)

if not df.empty:

    management_summary = pd.DataFrame({
        "Business KPI": [
            "Total Sales (INR)",
            "Total Profit (INR)",
            "Total Orders",
            "Total Units Sold",
            "Average Order Value (INR)",
            "Profit Margin (%)"
        ],
        "Value": [
            round(total_sales, 2),
            round(total_profit, 2),
            total_orders,
            total_units,
            round(average_order_value, 2),
            round(profit_margin, 2)
        ]
    })

    st.subheader("Business Performance Summary")

    st.dataframe(
        management_summary,
        use_container_width=True
    )

    st.download_button(
        label="📥 Download Management Summary",
        data=management_summary.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="amazon_india_management_summary.csv",
        mime="text/csv"
    )

else:
    st.warning(
        "No data available for management summary."
    )

st.success("Management Summary Report completed!")

