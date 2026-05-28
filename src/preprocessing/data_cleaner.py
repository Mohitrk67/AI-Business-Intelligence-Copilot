import re
from typing import Dict, Iterable, Optional, Tuple

import pandas as pd


MISSING_VALUE_TOKENS = {
    "",
    " ",
    "na",
    "n/a",
    "null",
    "none",
    "nan",
    "-",
    "--",
}

DEFAULT_NUMERIC_FIELDS = {"amount", "qty", "age"}
DEFAULT_DATE_FIELDS = {"date"}
DEFAULT_BOOLEAN_FIELDS = {"b2b"}
DEFAULT_CRITICAL_FIELDS = {"amount", "date"}


def load_data(file_path):
    return pd.read_csv(file_path)


def clean_column_name(column_name: object) -> str:
    """Convert one column name into a stable snake_case label."""

    cleaned = str(column_name).strip().lower()
    cleaned = re.sub(r"[\s\-/\.]+", "_", cleaned)
    cleaned = re.sub(r"[^0-9a-zA-Z_]+", "", cleaned)
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    return cleaned or "unnamed_column"


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    seen = {}
    cleaned_columns = []

    for column in df.columns:
        base_name = clean_column_name(column)
        count = seen.get(base_name, 0)
        seen[base_name] = count + 1
        cleaned_columns.append(base_name if count == 0 else f"{base_name}_{count + 1}")

    df.columns = cleaned_columns
    return df


def standardize_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for column in df.columns:
        if pd.api.types.is_object_dtype(df[column]) or pd.api.types.is_string_dtype(df[column]):
            normalized = df[column].astype("string").str.strip()
            missing_mask = normalized.str.lower().isin(MISSING_VALUE_TOKENS)
            df[column] = normalized.mask(missing_mask, pd.NA)

    return df


def trim_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    for column in df.columns:
        if pd.api.types.is_object_dtype(df[column]) or pd.api.types.is_string_dtype(df[column]):
            df[column] = df[column].astype("string").str.strip()

    return df


def remove_duplicate_rows(df: pd.DataFrame) -> Tuple[pd.DataFrame, int]:
    before = len(df)
    df = df.drop_duplicates().reset_index(drop=True)
    return df, before - len(df)


def clean_numeric_series(series: pd.Series) -> pd.Series:
    """
    Convert messy business numeric values into numbers.

    Handles values like "$1,200.50", "INR 2,500", "about 40 units",
    "(300.00)", and blank or placeholder values.
    """

    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")

    cleaned = series.astype("string").str.strip()
    cleaned = cleaned.str.replace(",", "", regex=False)
    cleaned = cleaned.str.replace(r"^\((.*)\)$", r"-\1", regex=True)

    extracted = cleaned.str.extract(r"(-?\d+(?:\.\d+)?)", expand=False)
    return pd.to_numeric(extracted, errors="coerce")


def parse_date_series(series: pd.Series) -> pd.Series:
    """
    Parse dates with flexible formats and retry non-day-first parsing when useful.
    """

    parsed = pd.to_datetime(series, errors="coerce", dayfirst=True, format="mixed")

    retry_mask = parsed.isna() & series.notna()
    if retry_mask.any():
        parsed_retry = pd.to_datetime(series[retry_mask], errors="coerce", format="mixed")
        parsed.loc[retry_mask] = parsed_retry

    return parsed


def clean_boolean_series(series: pd.Series) -> pd.Series:
    truthy = {"true", "yes", "y", "1", "business", "b2b"}
    falsy = {"false", "no", "n", "0", "consumer", "non-b2b", "non b2b", "b2c"}

    normalized = series.astype("string").str.strip().str.lower()
    return normalized.map(lambda value: True if value in truthy else False if value in falsy else pd.NA)


def _resolve_fields(columns: Iterable[str], selected_fields: Optional[Iterable[str]], default_fields: set) -> set:
    if selected_fields is None:
        selected_fields = default_fields
    return set(columns).intersection(set(selected_fields))


def _build_summary(original_df: pd.DataFrame) -> Dict[str, object]:
    return {
        "original_row_count": int(len(original_df)),
        "cleaned_row_count": int(len(original_df)),
        "duplicate_rows_removed": 0,
        "columns_standardized": int(len(original_df.columns)),
        "numeric_fields_cleaned": [],
        "date_fields_parsed": [],
        "boolean_fields_cleaned": [],
        "rows_dropped_due_to_missing_critical_fields": 0,
        "missing_values_after_cleaning": {},
    }


def clean_data(
    df: pd.DataFrame,
    numeric_fields: Optional[Iterable[str]] = None,
    date_fields: Optional[Iterable[str]] = None,
    boolean_fields: Optional[Iterable[str]] = None,
    critical_fields: Optional[Iterable[str]] = None,
    return_summary: bool = False,
):
    """
    Clean a dataframe dynamically for mapped business analytics fields.

    By default this preserves the existing return shape and returns only the
    cleaned dataframe. Pass return_summary=True when the Streamlit app needs
    displayable cleaning metrics.
    """

    original_df = df.copy()
    summary = _build_summary(original_df)

    cleaned_df = clean_column_names(original_df)
    cleaned_df = standardize_missing_values(cleaned_df)
    cleaned_df = trim_text_columns(cleaned_df)
    cleaned_df, duplicate_count = remove_duplicate_rows(cleaned_df)

    summary["duplicate_rows_removed"] = int(duplicate_count)

    numeric_columns = _resolve_fields(cleaned_df.columns, numeric_fields, DEFAULT_NUMERIC_FIELDS)
    date_columns = _resolve_fields(cleaned_df.columns, date_fields, DEFAULT_DATE_FIELDS)
    boolean_columns = _resolve_fields(cleaned_df.columns, boolean_fields, DEFAULT_BOOLEAN_FIELDS)

    for column in sorted(numeric_columns):
        cleaned_df[column] = clean_numeric_series(cleaned_df[column])
        summary["numeric_fields_cleaned"].append(column)

    for column in sorted(date_columns):
        cleaned_df[column] = parse_date_series(cleaned_df[column])
        summary["date_fields_parsed"].append(column)

    for column in sorted(boolean_columns):
        cleaned_df[column] = clean_boolean_series(cleaned_df[column])
        summary["boolean_fields_cleaned"].append(column)

    if critical_fields is None:
        critical_fields = DEFAULT_CRITICAL_FIELDS

    critical_columns = [column for column in critical_fields if column in cleaned_df.columns]
    before_drop = len(cleaned_df)

    if critical_columns:
        cleaned_df = cleaned_df.dropna(subset=critical_columns).reset_index(drop=True)

    summary["rows_dropped_due_to_missing_critical_fields"] = int(before_drop - len(cleaned_df))
    summary["cleaned_row_count"] = int(len(cleaned_df))
    summary["missing_values_after_cleaning"] = {
        column: int(value)
        for column, value in cleaned_df.isna().sum().items()
        if int(value) > 0
    }

    if return_summary:
        return cleaned_df, summary

    return cleaned_df


def fix_data_types(df):
    return clean_data(df)


if __name__ == "__main__":
    file_path = "data/raw/dataset.csv"
    df = load_data(file_path)
    df_cleaned, cleaning_summary = clean_data(df, return_summary=True)

    print("\nCLEANING SUMMARY:")
    for key, value in cleaning_summary.items():
        print(f"{key}: {value}")

    output_path = "data/processed/cleaned_dataset.csv"
    df_cleaned.to_csv(output_path, index=False)
    print("\nCleaned dataset saved to:", output_path)
