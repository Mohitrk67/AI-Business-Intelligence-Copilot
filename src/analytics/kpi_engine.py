import pandas as pd


def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def calculate_kpis(df):
    total_orders = df["order_id"].nunique()
    total_revenue = df["amount"].sum()
    total_quantity_sold = df["qty"].sum()
    average_order_value = df["amount"].mean()
    average_customer_age = df["age"].mean()
    b2b_orders = df[df["b2b"] == True].shape[0]
    non_b2b_orders = df[df["b2b"] == False].shape[0]

    kpi_summary = {
        "Total Orders": total_orders,
        "Total Revenue": total_revenue,
        "Total Quantity Sold": total_quantity_sold,
        "Average Order Value": average_order_value,
        "Average Customer Age": average_customer_age,
        "B2B Orders": b2b_orders,
        "Non-B2B Orders": non_b2b_orders
    }

    return kpi_summary


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)

    kpis = calculate_kpis(df)

    print("\nKPI SUMMARY")
    print("=" * 40)

    for key, value in kpis.items():
        print(f"{key}: {value}")