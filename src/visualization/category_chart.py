import pandas as pd
import matplotlib.pyplot as plt


def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def category_revenue(df):
    category_rev = (
        df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )
    return category_rev


def plot_category_revenue(category_rev):
    plt.figure(figsize=(10, 6))
    category_rev.plot(kind="bar")
    plt.title("Revenue by Category")
    plt.xlabel("Category")
    plt.ylabel("Revenue")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("outputs/charts/category_revenue_chart.png")
    plt.show()


if __name__ == "__main__":
    file_path = "data/processed/cleaned_dataset.csv"
    df = load_data(file_path)

    category_rev = category_revenue(df)
    print(category_rev)

    plot_category_revenue(category_rev)