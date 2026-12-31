"""Data loading, cleaning and filtering functions."""
from pathlib import Path

import numpy as np
import pandas as pd
from pandas.api.types import is_datetime64_any_dtype, is_numeric_dtype


def find_dataset(folder="data"):
    """Return the first CSV file inside the data/ folder (or None)."""
    files = sorted(Path(folder).glob("*.csv"))
    return files[0] if files else None


def prepare_hotel_data(df):
    """Cleaning that only applies to the hotel bookings dataset."""
    df = df.copy()
    # The arrival date is split over 3 columns, so join them into one real date
    df["arrival_date"] = pd.to_datetime(
        df["arrival_date_year"].astype(str) + "-"
        + df["arrival_date_month"].astype(str) + "-"
        + df["arrival_date_day_of_month"].astype(str),
        format="%Y-%B-%d", errors="coerce",
    )
    df = df.drop(columns=["arrival_date_year", "arrival_date_month",
                          "arrival_date_week_number", "arrival_date_day_of_month"])
    # These columns hold numbers, but they are really labels
    df["is_canceled"] = df["is_canceled"].map({0: "Not canceled", 1: "Canceled"})
    df["is_repeated_guest"] = df["is_repeated_guest"].map({0: "New", 1: "Repeated"})
    # Replace short codes with words a viewer can understand
    df["meal"] = df["meal"].str.strip().replace({
        "BB": "Bed & breakfast", "HB": "Half board", "FB": "Full board",
        "SC": "No meal", "Undefined": "No meal"})
    df["market_segment"] = df["market_segment"].replace({
        "Online TA": "Online agent", "Offline TA/TO": "Offline agent",
        "Complementary": "Free stay"})
    df["agent"] = df["agent"].astype("Int64").astype("string")
    df["children"] = df["children"].fillna(0)
    # Impossible rows: no guests at all, negative price, one extreme price
    guests = df["adults"] + df["children"] + df["babies"]
    df = df[(guests > 0) & (df["adr"] >= 0) & (df["adr"] < 5000)].copy()
    df["total_nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    return df


def clean_data(df):
    """Clean any dataset. Returns (clean dataframe, report dictionary)."""
    report = {"Rows before": len(df), "Missing cells before": int(df.isna().sum().sum())}

    df = df.copy()
    df.columns = df.columns.str.strip().str.lower().str.replace(r"\s+", "_", regex=True)

    report["Duplicate rows removed"] = int(df.duplicated().sum())
    df = df.drop_duplicates()

    if {"arrival_date_year", "is_canceled", "adr"} <= set(df.columns):
        df = prepare_hotel_data(df)

    # Columns that are mostly empty are not useful
    mostly_empty = [c for c in df.columns if df[c].isna().mean() > 0.5]
    df = df.drop(columns=mostly_empty)
    report["Columns dropped (over 50% empty)"] = ", ".join(mostly_empty) or "none"

    for col in df.columns:
        if is_datetime64_any_dtype(df[col]):
            continue
        if is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
            continue
        if "date" in col or "time" in col:
            parsed = pd.to_datetime(df[col], errors="coerce")
            if parsed.notna().mean() > 0.8:
                df[col] = parsed
                continue
        df[col] = df[col].astype("string").str.strip().fillna("Unknown").astype(object)

    report["Rows after"] = len(df)
    report["Missing cells after"] = int(df.isna().sum().sum())
    return df.reset_index(drop=True), report


def column_types(df, max_categories=30):
    """Split columns into date, numerical and categorical lists."""
    dates = [c for c in df.columns if is_datetime64_any_dtype(df[c])]
    numbers = [c for c in df.columns if is_numeric_dtype(df[c])]
    text = [c for c in df.columns if c not in dates + numbers]
    # Columns with too many different values (names, IDs) are bad for charts
    categories = [c for c in text if 2 <= df[c].nunique() <= max_categories]
    return dates, numbers, categories, text


def apply_filters(df, date_col=None, date_range=None, cat_col=None, cat_value="All",
                  multi_col=None, multi_values=None, num_col=None, num_range=None,
                  search="", search_cols=None):
    """Apply every filter together and return the filtered rows."""
    mask = np.ones(len(df), dtype=bool)
    if date_col and date_range and len(date_range) == 2:
        start = pd.Timestamp(date_range[0])
        end = pd.Timestamp(date_range[1]) + pd.Timedelta(days=1)
        mask &= ((df[date_col] >= start) & (df[date_col] < end)).to_numpy()
    if cat_col and cat_value != "All":
        mask &= (df[cat_col] == cat_value).to_numpy()
    if multi_col and multi_values:
        mask &= df[multi_col].isin(multi_values).to_numpy()
    if num_col and num_range:
        mask &= df[num_col].between(*num_range).to_numpy()
    if search.strip() and search_cols:
        found = np.zeros(len(df), dtype=bool)
        for col in search_cols:
            found |= (df[col].astype(str).str.lower()
                      .str.contains(search.strip().lower(), regex=False).to_numpy(dtype=bool))
        mask &= found
    return df[mask]
