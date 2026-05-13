import pandas as pd


# -----------------------------
# INTERNAL FIELD DEFINITIONS
# -----------------------------
INTERNAL_FIELDS = {
    "amount": {
        "label": "Revenue / Sales Amount",
        "keywords": [
            "amount", "revenue", "sales", "sale", "total",
            "price", "value", "order_value", "transaction_amount"
        ]
    },
    "category": {
        "label": "Product Category",
        "keywords": [
            "category", "product_category", "department",
            "segment", "product_type", "item_category"
        ]
    },
    "channel": {
        "label": "Sales Channel / Platform",
        "keywords": [
            "channel", "platform", "marketplace",
            "source", "store", "sales_channel"
        ]
    },
    "ship_state": {
        "label": "State / Region",
        "keywords": [
            "state", "region", "province", "territory",
            "ship_state", "shipping_state"
        ]
    },
    "date": {
        "label": "Transaction Date",
        "keywords": [
            "date", "order_date", "transaction_date",
            "purchase_date", "invoice_date", "created_at"
        ]
    },
    "order_id": {
        "label": "Order / Transaction ID",
        "keywords": [
            "order_id", "order", "transaction_id",
            "invoice_id", "id", "order_number"
        ]
    },
    "qty": {
        "label": "Quantity Sold",
        "keywords": [
            "qty", "quantity", "units", "units_sold",
            "count", "item_count"
        ]
    },
    "ship_city": {
        "label": "City",
        "keywords": [
            "city", "town", "ship_city", "shipping_city"
        ]
    },
    "age": {
        "label": "Customer Age",
        "keywords": [
            "age", "customer_age", "buyer_age"
        ]
    },
    "b2b": {
        "label": "Business Customer Flag",
        "keywords": [
            "b2b", "business", "customer_type",
            "business_customer", "customer_segment"
        ]
    },
}


# -----------------------------
# FILE LOADING
# -----------------------------
def load_uploaded_file(uploaded_file):
    """
    Load a single uploaded CSV or Excel file into a pandas dataframe.
    """

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".csv"):
        return pd.read_csv(uploaded_file)

    if file_name.endswith(".xlsx"):
        return pd.read_excel(uploaded_file)

    raise ValueError("Unsupported file format. Please upload a CSV or Excel file.")


def load_multiple_uploaded_files(uploaded_files):
    """
    Load and combine multiple uploaded CSV or Excel files.
    A source_file column is added so the user can trace where each row came from.
    """

    dataframes = []

    for uploaded_file in uploaded_files:
        df = load_uploaded_file(uploaded_file)
        df["source_file"] = uploaded_file.name
        dataframes.append(df)

    if not dataframes:
        return pd.DataFrame()

    return pd.concat(dataframes, ignore_index=True)


# -----------------------------
# SMART COLUMN SUGGESTION
# -----------------------------
def _normalize_column_name(column_name):
    """
    Normalize column names so matching becomes easier.
    """

    return (
        str(column_name)
        .lower()
        .strip()
        .replace(" ", "_")
        .replace("-", "_")
        .replace(".", "_")
        .replace("/", "_")
    )


def suggest_column_mapping(df):
    """
    Suggest mappings from uploaded dataset columns to internal analytics fields.
    The user can still override these suggestions in the UI.
    """

    suggestions = {}
    columns = list(df.columns)

    normalized_columns = {
        col: _normalize_column_name(col)
        for col in columns
    }

    used_columns = set()

    for internal_field, config in INTERNAL_FIELDS.items():
        suggested_col = "-- Select Column --"

        for col, normalized_col in normalized_columns.items():
            if col in used_columns:
                continue

            for keyword in config["keywords"]:
                normalized_keyword = _normalize_column_name(keyword)

                if normalized_keyword in normalized_col:
                    suggested_col = col
                    used_columns.add(col)
                    break

            if suggested_col != "-- Select Column --":
                break

        suggestions[internal_field] = suggested_col

    return suggestions


# -----------------------------
# CURRENCY DETECTION
# -----------------------------
def detect_currency(df):
    """
    Detect currency from uploaded dataset.

    Detection order:
    1. Currency-like columns, such as currency, currency_code, payment_currency.
    2. Symbols or currency codes inside amount-like columns.
    3. Default fallback to USD symbol.
    """

    currency_map = {
        "usd": "$",
        "us dollar": "$",
        "dollar": "$",
        "$": "$",

        "inr": "₹",
        "indian rupee": "₹",
        "rupee": "₹",
        "rs": "₹",
        "₹": "₹",

        "eur": "€",
        "euro": "€",
        "€": "€",

        "gbp": "£",
        "british pound": "£",
        "pound": "£",
        "£": "£",

        "cad": "C$",
        "canadian dollar": "C$",

        "aud": "A$",
        "australian dollar": "A$",
    }

    # 1. Check explicit currency columns
    currency_column_keywords = [
        "currency",
        "currency_code",
        "payment_currency",
        "transaction_currency"
    ]

    for col in df.columns:
        col_lower = _normalize_column_name(col)

        if any(keyword in col_lower for keyword in currency_column_keywords):
            sample_values = (
                df[col]
                .dropna()
                .astype(str)
                .str.lower()
                .str.strip()
                .head(50)
            )

            for value in sample_values:
                for key, symbol in currency_map.items():
                    if key in value:
                        return symbol

    # 2. Check amount-like columns for symbols or codes
    amount_keywords = [
        "amount",
        "revenue",
        "sales",
        "sale",
        "price",
        "value",
        "total",
        "order_value",
        "transaction_amount"
    ]

    for col in df.columns:
        col_lower = _normalize_column_name(col)

        if any(keyword in col_lower for keyword in amount_keywords):
            sample_values = (
                df[col]
                .dropna()
                .astype(str)
                .str.lower()
                .str.strip()
                .head(50)
            )

            for value in sample_values:
                for key, symbol in currency_map.items():
                    if key in value:
                        return symbol

    # 3. Fallback
    return "$"


# -----------------------------
# DATAFRAME NORMALIZATION
# -----------------------------
def _clean_numeric_series(series):
    """
    Convert messy numeric columns into numeric values.

    Handles:
    - $1,200.50
    - ₹2,500
    - 3000
    - 4,500
    """

    return pd.to_numeric(
        series
        .astype(str)
        .str.replace(",", "", regex=False)
        .str.replace("$", "", regex=False)
        .str.replace("₹", "", regex=False)
        .str.replace("€", "", regex=False)
        .str.replace("£", "", regex=False)
        .str.replace("C$", "", regex=False)
        .str.replace("A$", "", regex=False)
        .str.strip(),
        errors="coerce"
    )


def normalize_dataframe(df, mapping_dict):
    """
    Normalize uploaded dataset into the internal schema.

    This function does not require every field.
    It only normalizes fields selected by the user or suggested by the system.
    """

    normalized_df = pd.DataFrame()

    for internal_col, uploaded_col in mapping_dict.items():
        if uploaded_col and uploaded_col != "-- Select Column --":
            normalized_df[internal_col] = df[uploaded_col]

    if normalized_df.empty:
        return normalized_df

    # Amount
    if "amount" in normalized_df.columns:
        normalized_df["amount"] = _clean_numeric_series(normalized_df["amount"])

    # Quantity
    if "qty" in normalized_df.columns:
        normalized_df["qty"] = _clean_numeric_series(normalized_df["qty"])

    # Age
    if "age" in normalized_df.columns:
        normalized_df["age"] = _clean_numeric_series(normalized_df["age"])

    # Date
    if "date" in normalized_df.columns:
        normalized_df["date"] = pd.to_datetime(
            normalized_df["date"],
            errors="coerce"
        )

    # B2B
    if "b2b" in normalized_df.columns:
        normalized_df["b2b"] = (
            normalized_df["b2b"]
            .astype(str)
            .str.lower()
            .str.strip()
            .map({
                "true": True,
                "yes": True,
                "1": True,
                "business": True,
                "b2b": True,
                "false": False,
                "no": False,
                "0": False,
                "consumer": False,
                "non-b2b": False,
                "non b2b": False
            })
        )

    # Drop rows only where mapped critical values are invalid.
    critical_columns = []

    if "amount" in normalized_df.columns:
        critical_columns.append("amount")

    if "date" in normalized_df.columns:
        critical_columns.append("date")

    if critical_columns:
        normalized_df = normalized_df.dropna(subset=critical_columns)

    return normalized_df


# -----------------------------
# FIELD CHECK HELPERS
# -----------------------------
def get_available_fields(df):
    return list(df.columns)


def has_fields(df, required_fields):
    return all(field in df.columns for field in required_fields)


def missing_fields(df, required_fields):
    return [field for field in required_fields if field not in df.columns]