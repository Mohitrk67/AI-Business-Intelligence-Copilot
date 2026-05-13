import pandas as pd


def load_data(file_path):
    return pd.read_csv(file_path)


def category_analysis(df):
    if "category" not in df.columns or "amount" not in df.columns:
        return None, None

    revenue_by_category = (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    quantity_by_category = None
    if "qty" in df.columns:
        quantity_by_category = (
            df.groupby("category")["qty"]
            .sum()
            .sort_values(ascending=False)
        )

    return revenue_by_category, quantity_by_category


def channel_analysis(df):
    if "channel" not in df.columns or "amount" not in df.columns:
        return None, None

    revenue_by_channel = (
        df.groupby("channel")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    quantity_by_channel = None
    if "qty" in df.columns:
        quantity_by_channel = (
            df.groupby("channel")["qty"]
            .sum()
            .sort_values(ascending=False)
        )

    return revenue_by_channel, quantity_by_channel