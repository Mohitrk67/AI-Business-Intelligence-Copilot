import pandas as pd


def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def state_analysis(df):
    revenue_by_state = (
        df.groupby("ship_state")["amount"]
        .sum()
        .sort_values(ascending=False)
    )
    return revenue_by_state


def city_analysis(df):
    revenue_by_city = (
        df.groupby("ship_city")["amount"]
        .sum()
        .sort_values(ascending=False)
    )
    return revenue_by_city


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)

    state_rev = state_analysis(df)
    city_rev = city_analysis(df)

    print("\nSTATE REVENUE")
    print("=" * 40)
    print(state_rev.head(10))   # top 10 states

    print("\nCITY REVENUE")
    print("=" * 40)
    print(city_rev.head(10))    # top 10 cities