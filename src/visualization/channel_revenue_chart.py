import pandas as pd
import matplotlib.pyplot as plt


def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def channel_revenue(df):
    channel_rev = (
        df.groupby("channel")["amount"]
        .sum()
        .sort_values(ascending=False)
    )
    return channel_rev


def plot_channel_revenue(channel_rev):
    plt.figure(figsize=(10, 6))
    channel_rev.plot(kind="bar")
    plt.title("Revenue by Channel")
    plt.xlabel("Channel")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("outputs/charts/channel_revenue_chart.png")
    plt.show()


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)

    channel_rev = channel_revenue(df)
    print(channel_rev)

    plot_channel_revenue(channel_rev)