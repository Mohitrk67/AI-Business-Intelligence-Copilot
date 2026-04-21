import pandas as pd


def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def category_analysis(df):
    revenue_by_category = df.groupby("category")["amount"].sum().sort_values(ascending=False)
    quantity_by_category = df.groupby("category")["qty"].sum().sort_values(ascending=False)

    return revenue_by_category, quantity_by_category


def channel_analysis(df):
    revenue_by_channel = df.groupby("channel")["amount"].sum().sort_values(ascending=False)
    quantity_by_channel = df.groupby("channel")["qty"].sum().sort_values(ascending=False)

    return revenue_by_channel, quantity_by_channel


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)

    cat_rev, cat_qty = category_analysis(df)
    ch_rev, ch_qty = channel_analysis(df)

    print("\nCATEGORY REVENUE")
    print("="*40)
    print(cat_rev)

    print("\nCATEGORY QUANTITY SOLD")
    print("="*40)
    print(cat_qty)

    print("\nCHANNEL REVENUE")
    print("="*40)
    print(ch_rev)

    print("\nCHANNEL QUANTITY SOLD")
    print("="*40)
    print(ch_qty)