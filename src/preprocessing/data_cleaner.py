import pandas as pd


def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


def clean_column_names(df):
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("-", "_")
    )
    return df


def fix_data_types(df):
    # Convert date column to datetime
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")

    # Convert qty to numeric
    df["qty"] = pd.to_numeric(df["qty"], errors="coerce")

    # Convert amount to numeric just to be safe
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    return df


def clean_data(df):
    df = clean_column_names(df)
    df = fix_data_types(df)
    return df


if __name__ == "__main__":
    file_path = "data/raw/dataset.csv"
    df = load_data(file_path)

    print("\nRAW COLUMN NAMES:")
    print(df.columns.tolist())

    df_cleaned = clean_data(df)

    print("\nCLEANED COLUMN NAMES:")
    print(df_cleaned.columns.tolist())

    print("\nUPDATED DATA TYPES:")
    print(df_cleaned.dtypes)

    print("\nFIRST 5 ROWS OF CLEANED DATA:")
    print(df_cleaned.head())

    output_path = "data/processed/cleaned_dataset.csv"
    df_cleaned.to_csv(output_path, index=False)
    print("\nCleaned dataset saved to:", output_path)