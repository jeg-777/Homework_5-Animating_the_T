import pandas as pd
from pydantic import BaseModel, computed_field
# represents orange line and its computed properties

class SubwayLine(BaseModel):
    model_config = {"arbitrary_types_allowed": True}
    route_name: str
    route_id:   str
    df:         pd.DataFrame
    stop_names: list[str]  # ordered display names from acquire.get_ordered_stops()

    @computed_field
    @property
    def stops(self) -> list[str]:
        #Ordered list of station display names along the line
        return self.stop_names

    @computed_field
    @property
    def dates(self) -> list[str]:
        #list of service dates in February as 'YYYY-MM-DD' strings
        return sorted(self.df["service_date"].dt.strftime("%Y-%m-%d").unique().tolist())

    @computed_field
    @property
    def daily_avg_travel(self) -> dict[str, float]:
        #Date string → mean actual total travel time (seconds) across all trips
        trip_totals = (
            self.df.groupby(["trip_id", "service_date"])["total_travel_time"]
            .first()
            .reset_index()
        )
        result = (
            trip_totals.groupby("service_date")["total_travel_time"]
            .mean()
        )
        return {k.strftime("%Y-%m-%d"): float(v) for k, v in result.items()}

    @computed_field
    @property
    def daily_avg_scheduled(self) -> dict[str, float]:
        #Date string → mean scheduled total travel time (seconds) across matched trips
        trip_totals = (
            self.df.dropna(subset=["total_scheduled_time"])
            .groupby(["trip_id", "service_date"])["total_scheduled_time"]
            .first()
            .reset_index()
        )
        result = (
            trip_totals.groupby("service_date")["total_scheduled_time"]
            .mean()
        )
        return {k.strftime("%Y-%m-%d"): float(v) for k, v in result.items()}

    @computed_field
    @property
    def travel_by_stop_and_day(self) -> pd.DataFrame:
        # pivot table of rows as stations, cols as dates with mean travel time per day
        df = self.df.copy()
        df["date_str"] = df["service_date"].dt.strftime("%Y-%m-%d")

        pivot = df.pivot_table(
            index="parent_station",
            columns="date_str",
            values="travel_time_seconds",
            aggfunc="mean",
        )

        # Reindex rows to geographic order using place IDs, then rename to display names
        from acquire import ORANGE_LINE_STOPS
        place_ids    = list(ORANGE_LINE_STOPS.keys())
        display_names = list(ORANGE_LINE_STOPS.values())

        pivot = pivot.reindex(place_ids)
        pivot.index = display_names

        # Ensure columns are sorted by date
        pivot = pivot[sorted(pivot.columns)]

        return pivot

# sanity check when running it myself
if __name__ == "__main__":
    from acquire import get_february_dataframe, get_ordered_stops

    df    = get_february_dataframe()
    stops = get_ordered_stops()

    line = SubwayLine(
        route_name="Orange Line",
        route_id="Orange",
        df=df,
        stop_names=stops,
    )

    print("Stops:", line.stops)
    print("Dates:", line.dates)
    print("\ndaily_avg_travel (first 5):")
    for d, v in list(line.daily_avg_travel.items())[:5]:
        print(print(f"  {d}: {v:.1f}s"))
    print("\ndaily_avg_scheduled (first 5):")
    for d, v in list(line.daily_avg_scheduled.items())[:5]:
        print(f"  {d}: {v:.1f}s")
    print("\ntravel_by_stop_and_day shape:", line.travel_by_stop_and_day.shape)
    print(line.travel_by_stop_and_day)