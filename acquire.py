import pandas as pd
from pathlib import Path

# this file retrieves raw LAMP data, returns df of Orange Line data in Feb 2026

BASE_URL = (
    "https://performancedata.mbta.com/lamp/subway-on-time-performance-v1/"
    "{date}-subway-on-time-performance-v1.parquet"
)
CACHE_PATH = Path("february_orange_data.parquet")
ROUTE_ID   = "Orange"

# stops are in order in a dict of their ids and the plain english name associated
ORANGE_LINE_STOPS = {
    "place-ogmnl": "Oak Grove",
    "place-mlmnl": "Malden Center",
    "place-welln": "Wellington",
    "place-astao": "Assembly",
    "place-sull":  "Sullivan Square",
    "place-ccmnl": "Community College",
    "place-north": "North Station",
    "place-haecl": "Haymarket",
    "place-state": "State",
    "place-dwnxg": "Downtown Crossing",
    "place-chncl": "Chinatown",
    "place-tumnl": "Tufts Medical Center",
    "place-bbsta": "Back Bay",
    "place-masta": "Massachusetts Avenue",
    "place-rugg":  "Ruggles",
    "place-rcmnl": "Roxbury Crossing",
    "place-jaksn": "Jackson Square",
    "place-sbmnl": "Stony Brook",
    "place-grnst": "Green Street",
    "place-forhl": "Forest Hills",
}

def _fetch_one_day(date_str: str) -> pd.DataFrame:
    # grabs single day of Orange line
    url = BASE_URL.format(date=date_str)
    df = pd.read_parquet(url)
    return df[df["trunk_route_id"] == ROUTE_ID].copy()

def fetch_february(use_cache: bool = True) -> pd.DataFrame:
    # grabs all of Feb 2026 and downloads from LAMP to parquet
    # once saved it loads from the saved parquet
    if use_cache and CACHE_PATH.exists():
        print(f"Loading from cache: {CACHE_PATH}")
        return pd.read_parquet(CACHE_PATH)

    print("Fetching February 2026 from LAMP...")
    frames = []
    for day in range(1, 29):
        date_str = f"2026-02-{day:02d}"
        try:
            df_day = _fetch_one_day(date_str)
            frames.append(df_day)
            print(f"  ✓ {date_str}  ({len(df_day):,} rows)")
        except Exception as e:
            print(f"  ✗ {date_str}  failed: {e}")

    df = pd.concat(frames, ignore_index=True)
    df.to_parquet(CACHE_PATH)
    print(f"Cached to {CACHE_PATH}  ({len(df):,} total rows)")
    return df

def clean(df: pd.DataFrame) -> pd.DataFrame:
    # completes each specified clearning step and returns a final Dataframe
    df = df.copy()

    # Parse dates — LAMP stores service_date as an integer (20260201)
    df["service_date"] = pd.to_datetime(df["service_date"].astype(str), format="%Y%m%d")

    # Deduplicate — keep earliest stop_timestamp per trip-stop pair
    df["stop_timestamp"] = pd.to_numeric(df["stop_timestamp"], errors="coerce")
    df = df.sort_values("stop_timestamp", ascending=True)
    df = df.drop_duplicates(subset=["trip_id", "stop_id", "service_date"], keep="first")

    # Drop rows missing vals needed for aggregation
    required_cols = ["travel_time_seconds", "stop_sequence", "parent_station"]
    df = df.dropna(subset=required_cols)

    # Add geographic stop order (0 = Oak Grove, 19 = Forest Hills)
    stop_order_map = {place_id: i for i, place_id in enumerate(ORANGE_LINE_STOPS)}
    df["stop_order"] = df["parent_station"].map(stop_order_map)
    df = df.dropna(subset=["stop_order"])
    df["stop_order"] = df["stop_order"].astype(int)
    df["parent_station_name"] = df["parent_station"].map(ORANGE_LINE_STOPS)
    trip_span = (
        df.groupby(["trip_id", "service_date"])["stop_order"]
        .agg(["min", "max", "nunique"])
        .reset_index()
    )
    trip_span["expected_n_stops"] = trip_span["max"] - trip_span["min"] + 1
    complete_trips = trip_span[
        trip_span["nunique"] == trip_span["expected_n_stops"]
        ][["trip_id", "service_date"]]

    df = df.merge(complete_trips, on=["trip_id", "service_date"], how="inner")

    # Compute per-trip actual travel time (sum of segment times)
    trip_actual = (
        df.groupby(["trip_id", "service_date"])["travel_time_seconds"]
        .sum()
        .reset_index()
        .rename(columns={"travel_time_seconds": "total_travel_time"})
    )

    # Compute per-trip scheduled travel time (only for matched trips)
    df_sched = df.dropna(subset=["scheduled_travel_time"])
    trip_sched = (
        df_sched.groupby(["trip_id", "service_date"])["scheduled_travel_time"]
        .sum()
        .reset_index()
        .rename(columns={"scheduled_travel_time": "total_scheduled_time"})
    )

    # Build stop-level data for the heatmap (keep parent_station + stop_sequence)
    # We also attach a per-stop mean travel time used by the model later.
    stop_level = df[["trip_id", "service_date", "parent_station",
                     "parent_station_name", "stop_sequence",
                     "stop_order", "travel_time_seconds"]].copy()

    # Merge trip-level totals into stop-level data for convenience
    stop_level = stop_level.merge(trip_actual,  on=["trip_id", "service_date"], how="left")
    stop_level = stop_level.merge(trip_sched,   on=["trip_id", "service_date"], how="left")

    return stop_level

def get_february_dataframe() -> pd.DataFrame:
    # return cleaned DF
    raw = fetch_february(use_cache=True)
    return clean(raw)

def get_ordered_stops() -> list[str]:
    # grabs display names in order
    return list(ORANGE_LINE_STOPS.values())

# sanity check when running it myself
if __name__ == "__main__":
    df = get_february_dataframe()
    print(df.dtypes)
    print(df.head())
    print(f"\nShape: {df.shape}")
    print(f"Date range: {df['service_date'].min()} → {df['service_date'].max()}")
    print(f"Unique trips: {df['trip_id'].nunique()}")