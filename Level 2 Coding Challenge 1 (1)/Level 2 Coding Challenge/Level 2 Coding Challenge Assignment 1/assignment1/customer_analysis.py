#!/usr/bin/env python3
"""
customer_analysis.py

Aggregation and grouping pipelines for the customer shopping dataset

Usage:
    python customer_analysis.py customer_shopping_data.csv
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

# Data loading and Transformation
def load_data(path: Path) -> pd.DataFrame:
    # Read CSV and add a computed sales column (quantity x price)
    df = pd.read_csv(path)

    required = {"quantity", "price"}
    if not required.issubset(df.columns):
        missing = required - set(df.columns)
        raise ValueError(f"CSV missing column(s): {', '.join(missing)}")

    df["sales"] = df["quantity"] * df["price"]
    return df


# Aggregations
def population_by_gender(df: pd.DataFrame) -> pd.Series:
    # Count rows (population) grouped by gender
    return df["gender"].value_counts()


def sales_by_gender(df: pd.DataFrame) -> pd.Series:
    # Sum total sales grouped by gender
    return df.groupby("gender")["sales"].sum()


def most_used_payment_method(df: pd.DataFrame) -> str:
    # Return the most frequent payment method in the dataset
    return df["payment_method"].mode().iat[0]


def day_with_most_sales(df: pd.DataFrame) -> tuple[pd.Timestamp, float]:
    """
    Return (day, total_sales) for the day with the highest sales

    Dates are parsed day first to match the dataset
    """
    dates = pd.to_datetime(df["invoice_date"], dayfirst=True, errors="coerce")
    if dates.isna().any():
        raise ValueError("Some 'invoice_date' values could not be parsed.")

    sales_by_day = (
        df.assign(invoice_date_parsed=dates)
        .groupby("invoice_date_parsed")["sales"]
        .sum()
    )

    best_day = sales_by_day.idxmax()
    return best_day, sales_by_day.loc[best_day]


# Entry point
def main() -> None:
    parser = argparse.ArgumentParser(description="Aggregate shopping data.")
    parser.add_argument("csv", type=Path, help="Path to customer_shopping_data.csv")
    args = parser.parse_args()

    df = load_data(args.csv)

    # Population by gender
    pop = population_by_gender(df).rename_axis(None)
    print("\nPopulation by gender:\n" + pop.to_string())

    # Total sales by gender
    sales = sales_by_gender(df).rename_axis(None)
    sales_str = sales.apply(lambda x: f"${x:,.2f}").to_string()
    print("\nTotal sales by gender:\n" + sales_str)

    # Most used payment method
    print(f"\nMost used payment method: {most_used_payment_method(df)}")

    # Day with the most sales
    day, total = day_with_most_sales(df)
    print(f"Day with the most sales: {day.date()} (${total:,.2f})")


if __name__ == "__main__":
    main()
