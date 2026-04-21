import pandas as pd


def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def preprocess_date(df):
    df["date"] = pd.to_datetime(df["date"])
    df["year_month"] = df["date"].dt.to_period("M")
    return df


def revenue_trend(df):
    revenue_over_time = (
        df.groupby("year_month")["amount"]
        .sum()
        .sort_index(                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               )
    )
    return revenue_over_time


def order_trend(df):
    orders_over_time = (
        df.groupby("year_month")["order_id"]
        .nunique()
        .sort_index()
    )
    return orders_over_time


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)

    df = preprocess_date(df)
    revenue = revenue_trend(df)
    orders = order_trend(df)

    print("\nREVENUE OVER TIME")
    print("=" * 40)
    print(revenue)

    print("\nORDERS OVER TIME")
    print("=" * 40)
    print(orders)