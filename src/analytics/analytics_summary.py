import pandas as pd


def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def preprocess_date(df):
    df["date"] = pd.to_datetime(df["date"])
    df["year_month"] = df["date"].dt.to_period("M")
    return df


def calculate_kpis(df):
    total_orders = df["order_id"].nunique()
    total_revenue = df["amount"].sum()
    total_quantity = df["qty"].sum()
    average_order_value = round(df["amount"].mean(),2)
    average_customer_age = round(df["age"].mean(),2)
    b2b_orders = df[df["b2b"] == True].shape[0]
    non_b2b_orders = df[df["b2b"] == False].shape[0]

    return {
        "Total Orders": total_orders,
        "Total Revenue": total_revenue,
        "Total Quantity Sold": total_quantity,
        "Average Order Value": average_order_value,
        "Average Customer Age": average_customer_age,
        "B2B Orders": b2b_orders,
        "Non-B2B Orders": non_b2b_orders
    }


def get_top_category(df):
    return df.groupby("category")["amount"].sum().sort_values(ascending=False).idxmax()


def get_top_channel(df):
    return df.groupby("channel")["amount"].sum().sort_values(ascending=False).idxmax()


def get_top_state(df):
    return df.groupby("ship_state")["amount"].sum().sort_values(ascending=False).idxmax().title()


def get_top_city(df):
    return df.groupby("ship_city")["amount"].sum().sort_values(ascending=False).idxmax().title()


def get_best_revenue_month(df):
    revenue_over_time = df.groupby("year_month")["amount"].sum().sort_index()
    return revenue_over_time.idxmax(), revenue_over_time.max()


def get_best_orders_month(df):
    orders_over_time = df.groupby("year_month")["order_id"].nunique().sort_index()
    return orders_over_time.idxmax(), orders_over_time.max()


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)
    df = preprocess_date(df)

    kpis = calculate_kpis(df)
    top_category = get_top_category(df)
    top_channel = get_top_channel(df)
    top_state = get_top_state(df)
    top_city = get_top_city(df)
    best_revenue_month, best_revenue_value = get_best_revenue_month(df)
    best_orders_month, best_orders_value = get_best_orders_month(df)

    print("\nANALYTICS SUMMARY")
    print("=" * 50)

    print("\nKPI SUMMARY")
    print("-" * 30)
    for key, value in kpis.items():
        print(f"{key}: {value}")

    print("\nTOP BUSINESS DRIVERS")
    print("-" * 30)
    print(f"Top Category by Revenue: {top_category}")
    print(f"Top Channel by Revenue: {top_channel}")
    print(f"Top State by Revenue: {top_state}")
    print(f"Top City by Revenue: {top_city}")

    print("\nTIME-BASED HIGHLIGHTS")
    print("-" * 30)
    print(f"Best Revenue Month: {best_revenue_month} -> {best_revenue_value}")
    print(f"Best Orders Month: {best_orders_month} -> {best_orders_value}")