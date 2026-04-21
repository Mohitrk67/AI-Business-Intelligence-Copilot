import pandas as pd
import matplotlib.pyplot as plt


def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def state_revenue(df):
    state_rev = (
        df.groupby("ship_state")["amount"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )
    state_rev.index = state_rev.index.str.title()
    return state_rev


def plot_state_revenue(state_rev):
    plt.figure(figsize=(12, 6))
    state_rev.plot(kind="bar")
    plt.title("Top 10 States by Revenue")
    plt.xlabel("State")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("outputs/charts/state_revenue_chart.png")
    plt.show()


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)

    state_rev = state_revenue(df)
    print(state_rev)

    plot_state_revenue(state_rev)