import pandas as pd


def load_data(file_path):
    return pd.read_csv(file_path)


def calculate_kpis(df):
    kpi_summary = {}

    if "order_id" in df.columns:
        kpi_summary["Total Orders"] = df["order_id"].nunique()
    else:
        kpi_summary["Total Records"] = len(df)

    if "amount" in df.columns:
        kpi_summary["Total Revenue"] = df["amount"].sum()
        kpi_summary["Average Order Value"] = df["amount"].mean()

    if "qty" in df.columns:
        kpi_summary["Total Quantity Sold"] = df["qty"].sum()

    if "age" in df.columns:
        kpi_summary["Average Customer Age"] = df["age"].mean()

    if "b2b" in df.columns:
        kpi_summary["B2B Orders"] = df[df["b2b"] == True].shape[0]
        kpi_summary["Non-B2B Orders"] = df[df["b2b"] == False].shape[0]

    return kpi_summary