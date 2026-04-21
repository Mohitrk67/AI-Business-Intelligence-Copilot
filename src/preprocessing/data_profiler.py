import pandas as pd


def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def profile_data(df):
    print("\nDATASET PROFILE")
    print("=" * 50)

    print("\n1. Dataset Shape")
    print(df.shape)

    print("\n2. Column Names")
    print(df.columns.tolist())

    print("\n3. Data Types")
    print(df.dtypes)

    print("\n4. Missing Values")
    print(df.isnull().sum())

    print("\n5. Duplicate Rows")
    print(df.duplicated().sum())

    print("\n6. Basic Statistics")
    print(df.describe())

    print("\n7. First 5 Rows")
    print(df.head())


if __name__ == "__main__":
    file_path = "data\\raw\\dataset.csv"
    df = load_data(file_path)
    profile_data(df)