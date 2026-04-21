import pandas as pd
import matplotlib.pyplot as plt


def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def preprocess_date(df):
    df["date"] = pd.to_datetime(df["date"])
    df["year_month"] = df["date"].dt.to_period("M").astype(str)
    return df


def revenue_trend(df):
    monthly_revenue = (
        df.groupby("year_month")["amount"]
        .sum()
        .sort_index()
    )
    return monthly_revenue


def plot_revenue_trend(monthly_revenue):
    plt.figure(figsize=(12, 6))
    monthly_revenue.plot(kind="line", marker="o")
    plt.title("Monthly Revenue Trend")
    plt.xlabel("Month")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("outputs/charts/revenue_trend_chart.png")
    plt.show()


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)

    df = preprocess_date(df)
    monthly_revenue = revenue_trend(df)

    print(monthly_revenue)

    plot_revenue_trend(monthly_revenue)