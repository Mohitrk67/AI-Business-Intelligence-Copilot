import pandas as pd


def load_data(file_path):
    return pd.read_csv(file_path)


def state_analysis(df):
    if "ship_state" not in df.columns or "amount" not in df.columns:
        return None

    return (
        df.groupby("ship_state")["amount"]
        .sum()
        .sort_values(ascending=False)
    )


def city_analysis(df):
    if "ship_city" not in df.columns or "amount" not in df.columns:
        return None

    return (
        df.groupby("ship_city")["amount"]
        .sum()
        .sort_values(ascending=False)
    )