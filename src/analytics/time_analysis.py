import pandas as pd


def load_data(file_path):
    return pd.read_csv(file_path)


def preprocess_date(df):
    if "date" not in df.columns:
        return df

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.dropna(subset=["date"])
    df["year_month"] = df["date"].dt.to_period("M").astype(str)

    return df


def revenue_trend(df):
    if "year_month" not in df.columns or "amount" not in df.columns:
        return None

    return (
        df.groupby("year_month")["amount"]
        .sum()
        .sort_index()
    )


def order_trend(df):
    if "year_month" not in df.columns:
        return None

    if "order_id" in df.columns:
        return (
            df.groupby("year_month")["order_id"]
            .nunique()
            .sort_index()
        )

    return (
        df.groupby("year_month")
        .size()
        .sort_index()
    )