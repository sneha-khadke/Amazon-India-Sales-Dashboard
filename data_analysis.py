import pandas as pd

# Load dataset
file_path = "data/Amazon Sales Data India.xlsx"
df = pd.read_excel(file_path)

print("Original Dataset Shape:", df.shape)

# 1. Convert Order_Date into datetime
df["Order_Date"] = pd.to_datetime(
    df["Order_Date"], errors="coerce"
)

# 2. Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 3. Check duplicate orders
print("\nDuplicate Order IDs:")
print(df["Order_ID"].duplicated().sum())

# 4. Check invalid dates
print("\nInvalid Dates:")
print(df["Order_Date"].isnull().sum())

# 5. Basic sales statistics
print("\nSales Statistics:")
print(df[[
    "Quantity",
    "Total_Sales_INR",
    "Profit_INR"
]].describe())

# 6. Save cleaned dataset
df.to_csv("data/amazon_cleaned.csv", index=False)

print("\nCleaned dataset saved successfully!")

# STEP 5: Calculate Dashboard KPIs

total_sales = df["Total_Sales_INR"].sum()

total_profit = df["Profit_INR"].sum()

total_orders = df["Order_ID"].nunique()

total_units = df["Quantity"].sum()

average_order_value = total_sales / total_orders

profit_margin = (total_profit / total_sales) * 100

print("\n===== AMAZON INDIA DASHBOARD KPIs =====")

print(f"Total Sales: Rs. {total_sales:,.2f}")

print(f"Total Profit: Rs. {total_profit:,.2f}")

print(f"Total Orders: {total_orders:,}")

print(f"Total Units Sold: {total_units:,}")

print(f"Average Order Value: Rs. {average_order_value:,.2f}")

print(f"Profit Margin: {profit_margin:.2f}%")
