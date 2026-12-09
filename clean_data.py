"""
Data-cleaning pipeline for the Netflix Movies & TV Shows dataset.

Usage (from the project root):
    python src/clean_data.py
    python src/clean_data.py --raw data/raw/netflix_titles.csv --out data/processed/netflix_cleaned.csv

The same steps are walked through, one by one and with commentary, in
notebooks/netflix_cleaning_and_eda.ipynb.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

# Maps each maturity rating to a coarser audience group.
RATING_GROUPS = {
    "TV-Y": "Kids", "TV-G": "Kids", "G": "Kids",
    "TV-Y7": "Older Kids", "TV-Y7-FV": "Older Kids", "TV-PG": "Older Kids", "PG": "Older Kids",
    "TV-14": "Teens", "PG-13": "Teens",
    "TV-MA": "Adults", "R": "Adults", "NC-17": "Adults",
    "NR": "Unrated", "UR": "Unrated",
}

TEXT_COLS = ["show_id", "type", "title", "director", "cast", "country",
             "date_added", "rating", "duration", "listed_in", "description"]


def load_raw(path: str | Path) -> pd.DataFrame:
    """Read the raw CSV."""
    return pd.read_csv(path)


def split_multi(series: pd.Series) -> pd.Series:
    """'A, B, C' -> ['A', 'B', 'C'] (stripped, empty strings removed)."""
    return series.fillna("").apply(lambda s: [x.strip() for x in s.split(",") if x.strip()])


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned, analysis-ready copy of the raw Netflix dataframe."""
    df = df.copy()

    # 1. Strip stray whitespace in all text columns (e.g. date_added has leading spaces).
    for col in TEXT_COLS:
        df[col] = df[col].str.strip()

    # 2. Fix shifted values: 3 rows have the runtime ("74 min") in `rating` and NaN in `duration`.
    shifted = df["rating"].str.contains(r"\d+\s*min", na=False)
    df.loc[shifted, "duration"] = df.loc[shifted, "rating"]
    df.loc[shifted, "rating"] = np.nan

    # 3. Remove exact duplicates (none expected, kept as a safeguard).
    df = df.drop_duplicates().drop_duplicates(subset=["show_id"]).reset_index(drop=True)

    # 4. Dates -> datetime + calendar features.
    df["date_added"] = pd.to_datetime(df["date_added"], format="%B %d, %Y", errors="coerce")
    df["year_added"] = df["date_added"].dt.year.astype("Int64")
    df["month_added"] = df["date_added"].dt.month.astype("Int64")
    df["month_name"] = df["date_added"].dt.month_name()
    df["weekday_added"] = df["date_added"].dt.day_name()

    # 5. Split `duration` into a numeric value and a unit.
    dur = df["duration"].str.extract(r"(?P<value>\d+)\s*(?P<unit>min|Seasons?)", expand=True)
    value = pd.to_numeric(dur["value"])
    df["movie_minutes"] = value.where(dur["unit"] == "min")
    df["tv_seasons"] = value.where(dur["unit"].str.startswith("Season", na=False))

    # 6. Missing categorical values -> explicit "Unknown" (kept, not dropped, to preserve rows).
    for col in ["director", "cast", "country", "rating"]:
        df[col] = df[col].fillna("Unknown")

    # 7. Rating -> audience group.
    df["rating_group"] = df["rating"].map(RATING_GROUPS).fillna("Unknown")

    # 8. Multi-valued columns -> lists, plus convenient "primary" / count columns.
    df["country_list"] = split_multi(df["country"].replace("Unknown", ""))
    df["primary_country"] = df["country_list"].apply(lambda x: x[0] if x else "Unknown")
    df["n_countries"] = df["country_list"].str.len()

    df["genre_list"] = split_multi(df["listed_in"])
    df["primary_genre"] = df["genre_list"].apply(lambda x: x[0] if x else "Unknown")
    df["n_genres"] = df["genre_list"].str.len()

    df["cast_list"] = split_multi(df["cast"].replace("Unknown", ""))
    df["cast_size"] = df["cast_list"].str.len()
    df["director_list"] = split_multi(df["director"].replace("Unknown", ""))

    # 9. Content age at the time it was added to Netflix (can be negative for pre-release additions).
    df["years_to_netflix"] = df["year_added"] - df["release_year"]

    # 10. Text-length features (useful for text EDA).
    df["title_length"] = df["title"].str.len()
    df["description_words"] = df["description"].str.split().str.len()

    return df


def save(df: pd.DataFrame, out: str | Path) -> None:
    """Save to CSV (list columns are stored as ' | '-joined strings)."""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    flat = df.copy()
    for col in ["country_list", "genre_list", "cast_list", "director_list"]:
        flat[col] = flat[col].apply(" | ".join)
    flat.to_csv(out, index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean the Netflix titles dataset.")
    parser.add_argument("--raw", default="data/raw/netflix_titles.csv")
    parser.add_argument("--out", default="data/processed/netflix_cleaned.csv")
    args = parser.parse_args()

    raw = load_raw(args.raw)
    cleaned = clean(raw)
    save(cleaned, args.out)

    print(f"Raw shape     : {raw.shape}")
    print(f"Cleaned shape : {cleaned.shape}")
    print(f"Missing dates : {cleaned['date_added'].isna().sum()}")
    print(f"Saved to      : {args.out}")


if __name__ == "__main__":
    main()
