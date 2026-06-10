"""
data_cleaning.py
=================

This module contains functions for loading, validating and cleaning finance datasets.  It performs
the following operations:

* Verifies that required columns are present.
* Parses the date column into a proper ``datetime`` type.
* Handles missing and invalid values by removing or imputing them.
* Normalises string categories by stripping whitespace and capitalising.
* Removes duplicate rows based on the complete row content.
* Optionally filters out negative or zero revenue/expense values.
* Writes the cleaned dataset into an SQLite database for persistence.

The main entry point is ``load_and_clean_data()``, which returns a cleaned ``pandas.DataFrame`` and
persists it to a database.
"""

from __future__ import annotations

import os
import sqlite3
from typing import Iterable, Optional, Tuple

import numpy as np
import pandas as pd

# Define the default set of required columns
REQUIRED_COLUMNS: Tuple[str, ...] = ("Date", "Revenue", "Expense")

def validate_columns(columns: Iterable[str]) -> None:
    """Validate that the required columns exist in the input.

    Raises
    ------
    ValueError
        If any required column is missing.
    """
    missing = [col for col in REQUIRED_COLUMNS if col not in columns]
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(missing)}")


def clean_data(df: pd.DataFrame, remove_negative: bool = True) -> pd.DataFrame:
    """Clean and normalise a finance DataFrame.

    Parameters
    ----------
    df : pandas.DataFrame
        The raw data frame loaded from a CSV file.
    remove_negative : bool, optional
        Whether to drop rows with negative revenue or expense values.  Defaults to ``True``.

    Returns
    -------
    pandas.DataFrame
        A cleaned copy of the input DataFrame.
    """
    df = df.copy()
    # Validate required columns
    validate_columns(df.columns)

    # Rename columns to standard names (strip whitespace, capitalise)
    df.columns = [col.strip().title() for col in df.columns]

    # Parse Date column into datetime
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    # Drop rows with invalid dates
    df = df.dropna(subset=["Date"])

    # Convert numeric columns to floats
    for col in ["Revenue", "Expense"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Remove rows with missing revenue or expense
    df = df.dropna(subset=["Revenue", "Expense"])

    # Optionally remove negative or zero values
    if remove_negative:
        df = df[(df["Revenue"] >= 0) & (df["Expense"] >= 0)]

    # Fill any remaining NaNs with zeros
    df["Revenue"] = df["Revenue"].fillna(0.0)
    df["Expense"] = df["Expense"].fillna(0.0)

    # Normalise string columns: strip whitespace and title case
    for col in ["Category", "Region", "Product"]:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.strip()
                .str.title()
                .replace({"nan": None, "none": None})
            )

    # Remove duplicates
    df = df.drop_duplicates()

    return df.reset_index(drop=True)


def save_to_database(
    df: pd.DataFrame,
    db_path: str,
    table_name: str = "transactions",
    if_exists: str = "append",
) -> None:
    """Persist a cleaned DataFrame to an SQLite database.

    Parameters
    ----------
    df : pandas.DataFrame
        The cleaned data frame to persist.
    db_path : str
        Path to the SQLite database file.
    table_name : str, optional
        Name of the table to write into.  Defaults to ``"transactions"``.
    if_exists : str, optional
        Passed through to :func:`pandas.DataFrame.to_sql` (e.g. ``"append"`` or ``"replace"``).  Defaults to
        ``"append"``.
    """
    # Ensure the directory exists
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    # Write to SQLite
    with sqlite3.connect(db_path) as conn:
        df.to_sql(table_name, conn, if_exists=if_exists, index=False)


def load_and_clean_data(
    file_path: str,
    db_path: Optional[str] = None,
    table_name: str = "transactions",
    remove_negative: bool = True,
) -> pd.DataFrame:
    """Load a CSV file, clean it and optionally save it to an SQLite database.

    Parameters
    ----------
    file_path : str
        Path to the CSV file containing raw finance data.
    db_path : str, optional
        Path to the SQLite database file.  If provided, the cleaned data will be appended
        to the database table specified by ``table_name``.
    table_name : str, optional
        Name of the database table to create or append to.  Defaults to ``"transactions"``.
    remove_negative : bool, optional
        Whether to remove rows with negative revenue or expense values.  Defaults to ``True``.

    Returns
    -------
    pandas.DataFrame
        The cleaned DataFrame.
    """
    # Load CSV; treat empty strings and common na markers as NaN
    df = pd.read_csv(file_path, na_values=["", "na", "n/a", "null", "none", "-"], keep_default_na=True)
    cleaned_df = clean_data(df, remove_negative=remove_negative)
    if db_path:
        save_to_database(cleaned_df, db_path, table_name=table_name, if_exists="append")
    return cleaned_df
