"""
bikeshare.py

Explores bikeshare trip data for Chicago, New York City, and Washington.
Users can filter by city, month, and day, then view summary statistics
and optionally browse the raw data.

Data files needed (same directory as this script):
    chicago.csv
    new_york_city.csv
    washington.csv
"""

import time
import pandas as pd
import numpy as np


# city name -> csv filename
CITY_DATA = {
    "chicago": "chicago.csv",
    "new york city": "new_york_city.csv",
    "washington": "washington.csv",
}

VALID_MONTHS = ["all", "january", "february", "march", "april", "may", "june"]

VALID_DAYS = [
    "all", "monday", "tuesday", "wednesday",
    "thursday", "friday", "saturday", "sunday",
]

MONTH_MAP = {
    1: "January", 2: "February", 3: "March",
    4: "April",   5: "May",      6: "June",
}

DIVIDER = "-" * 60


def print_divider():
    """Print a separator line."""
    print("\n" + DIVIDER)


def timing(func):
    """Decorator that prints how long a stats function took to run."""
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        elapsed = time.time() - start
        print(f"\n  Computed in {elapsed:.4f} seconds.")
        print_divider()
        return result
    return wrapper


def get_filters():
    """
    Ask the user which city, month, and day they want to look at.

    Keeps looping until a valid answer is given for each question,
    so bad input won't crash anything.

    Returns:
        city  (str): one of the keys in CITY_DATA
        month (str): month name in lowercase, or 'all'
        day   (str): weekday name in lowercase, or 'all'
    """
    print("\n" + "=" * 60)
    print("  Welcome to the US Bikeshare Data Explorer")
    print("=" * 60)

    # city
    while True:
        raw = input(
            "\nWhich city would you like to explore?\n"
            "  Chicago, New York City, or Washington\n> "
        )
        city = raw.strip().lower()
        if city in CITY_DATA:
            break
        print(f"  '{raw}' is not a valid choice. Please try again.")

    # month
    while True:
        raw = input(
            "\nFilter by month? Type a month name or 'all' to skip.\n"
            "  Options: all, January, February, March, April, May, June\n> "
        )
        month = raw.strip().lower()
        if month in VALID_MONTHS:
            break
        print(f"  '{raw}' is not valid. Enter a month from January to June, or 'all'.")

    # day of week
    while True:
        raw = input(
            "\nFilter by day of the week? Type a day name or 'all' to skip.\n"
            "  Options: all, Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday\n> "
        )
        day = raw.strip().lower()
        if day in VALID_DAYS:
            break
        print(f"  '{raw}' is not valid. Please enter a weekday name or 'all'.")

    print_divider()
    print(f"\n  City: {city.title()}  |  Month: {month.title()}  |  Day: {day.title()}")
    print_divider()
    return city, month, day


def load_data(city, month, day):
    """
    Load the csv for the given city and apply month/day filters.

    Adds helper columns for month (int), day_of_week (string), and hour (int)
    so the stats functions don't have to repeat the parsing logic.

    Args:
        city (str): city name matching a key in CITY_DATA
        month (str): month to filter by, or 'all'
        day (str): weekday to filter by, or 'all'

    Returns:
        pd.DataFrame: filtered dataframe
    """
    print(f"\n  Loading data for {city.title()}...")
    df = pd.read_csv(CITY_DATA[city])

    df["Start Time"] = pd.to_datetime(df["Start Time"])
    df["month"] = df["Start Time"].dt.month
    df["day_of_week"] = df["Start Time"].dt.day_name().str.lower()
    df["hour"] = df["Start Time"].dt.hour

    if month != "all":
        month_num = VALID_MONTHS.index(month)  # january=1, february=2, etc.
        df = df[df["month"] == month_num]

    if day != "all":
        df = df[df["day_of_week"] == day]

    print(f"  {len(df):,} trips loaded after filtering.")
    return df


@timing
def time_stats(df):
    """Display the most common times of travel."""
    print("\nPOPULAR TIMES OF TRAVEL")
    print_divider()

    common_month_num = df["month"].mode()[0]
    common_month = MONTH_MAP.get(common_month_num, str(common_month_num))
    print(f"  Most common month     : {common_month}")

    common_day = df["day_of_week"].mode()[0].title()
    print(f"  Most common weekday   : {common_day}")

    # convert 24hr to 12hr for display
    common_hour = df["hour"].mode()[0]
    suffix = "AM" if common_hour < 12 else "PM"
    display_hour = common_hour if common_hour <= 12 else common_hour - 12
    display_hour = 12 if display_hour == 0 else display_hour
    print(f"  Most common start hour: {display_hour}:00 {suffix}  (hour {common_hour:02d})")


@timing
def station_stats(df):
    """
    Shows the most popular start station, end station, and full trip.

    Args:
        df (pd.DataFrame): filtered bikeshare data
    """
    print("\nPOPULAR STATIONS AND TRIPS")
    print_divider()

    common_start = df["Start Station"].mode()[0]
    common_end = df["End Station"].mode()[0]

    # combine start + end to find the most common full route
    df["Trip"] = df["Start Station"] + " -> " + df["End Station"]
    common_trip = df["Trip"].mode()[0]

    print(f"  Most common start station : {common_start}")
    print(f"  Most common end station   : {common_end}")
    print(f"  Most common trip          : {common_trip}")


@timing
def trip_duration_stats(df):
    """Print total and average trip duration in a readable format."""
    print("\nTRIP DURATION")
    print_divider()

    total_seconds = int(df["Trip Duration"].sum())
    mean_seconds = df["Trip Duration"].mean()

    def fmt(seconds):
        """Convert seconds to a h m s string."""
        h, rem = divmod(int(seconds), 3600)
        m, s = divmod(rem, 60)
        parts = []
        if h:
            parts.append(f"{h}h")
        if m:
            parts.append(f"{m}m")
        parts.append(f"{s}s")
        return " ".join(parts)

    print(f"  Total travel time   : {fmt(total_seconds)}  ({total_seconds:,} seconds)")
    print(f"  Average travel time : {fmt(mean_seconds)}  ({mean_seconds:,.1f} seconds)")


@timing
def user_stats(df):
    """
    Display info about the users in the dataset.

    Covers user type counts, gender breakdown, and birth year stats.
    Note that Washington doesn't have gender or birth year columns,
    so those sections are skipped when the data isn't there.

    Args:
        df (pd.DataFrame): filtered bikeshare dataframe
    """
    print("\nUSER INFORMATION")
    print_divider()

    print("  User types:")
    user_type_counts = df["User Type"].value_counts()
    for utype, count in user_type_counts.items():
        print(f"    {utype:<20} {count:>8,}")

    if "Gender" in df.columns:
        print("\n  Gender:")
        gender_counts = df["Gender"].value_counts()
        for gender, count in gender_counts.items():
            print(f"    {gender:<20} {count:>8,}")
        missing_gender = df["Gender"].isna().sum()
        if missing_gender:
            print(f"    {'(not specified)':<20} {missing_gender:>8,}")
    else:
        print("\n  Gender data not available for this city.")

    if "Birth Year" in df.columns:
        earliest = int(df["Birth Year"].min())
        most_recent = int(df["Birth Year"].max())
        most_common = int(df["Birth Year"].mode()[0])
        print(f"\n  Birth year stats:")
        print(f"    Earliest    : {earliest}")
        print(f"    Most recent : {most_recent}")
        print(f"    Most common : {most_common}")
    else:
        print("  Birth year data not available for this city.")


def display_raw_data(df):
    """
    Let the user page through the raw data 5 rows at a time.

    Prompts repeatedly until the user says no or runs out of rows.
    Derived columns (month, day_of_week, etc.) are hidden since they
    weren't in the original dataset.
    """
    # only show original columns
    display_cols = [c for c in df.columns if c not in ("month", "day_of_week", "hour", "Trip")]
    df_display = df[display_cols].reset_index(drop=True)

    total_rows = len(df_display)
    start_idx = 0
    chunk = 5

    while start_idx < total_rows:
        remaining = total_rows - start_idx
        rows_label = f"{min(chunk, remaining)} row(s)"
        prompt_label = "Would you like to see" if start_idx == 0 else "Show"

        while True:
            raw = input(
                f"\n  {prompt_label} {rows_label} of raw data? "
                f"({start_idx + 1}-{min(start_idx + chunk, total_rows)} of {total_rows:,})\n"
                "  Enter 'yes' or 'no': "
            ).strip().lower()

            if raw in ("yes", "no"):
                break
            print("  Please enter 'yes' or 'no'.")

        if raw == "no":
            print("  Skipping raw data display.")
            break

        end_idx = min(start_idx + chunk, total_rows)
        print()
        print(df_display.iloc[start_idx:end_idx].to_string(index=True))
        start_idx = end_idx

    if start_idx >= total_rows:
        print("\n  You've reached the end of the dataset.")


@timing
def additional_stats(df):
    """
    A few extra stats that go beyond the required questions.

    Shows busiest hours, top start stations, avg duration by user type,
    and the single longest trip in the filtered data.
    """
    print("\nADDITIONAL INSIGHTS")
    print_divider()

    # top 5 hours by trip volume
    print("  Trip count by hour (top 5):")
    hour_counts = (
        df.groupby("hour")["Trip Duration"]
        .count()
        .rename("trips")
        .sort_values(ascending=False)
        .head(5)
    )
    for hour, count in hour_counts.items():
        suffix = "AM" if hour < 12 else "PM"
        display_hour = hour if hour <= 12 else hour - 12
        display_hour = 12 if display_hour == 0 else display_hour
        bar = "#" * (count * 20 // hour_counts.max())
        print(f"    {display_hour:>2}:00 {suffix}  {bar:<20}  {count:,} trips")

    print("\n  Top 5 start stations:")
    top_stations = df["Start Station"].value_counts().head(5)
    for rank, (station, count) in enumerate(top_stations.items(), 1):
        print(f"    {rank}. {station} ({count:,} trips)")

    print("\n  Average trip duration by user type:")
    avg_by_type = df.groupby("User Type")["Trip Duration"].mean()
    for utype, avg in avg_by_type.items():
        mins, secs = divmod(int(avg), 60)
        print(f"    {utype:<20}  {mins}m {secs}s")

    # longest trip in filtered data
    longest_idx = df["Trip Duration"].idxmax()
    longest_row = df.loc[longest_idx]
    longest_mins, longest_secs = divmod(int(longest_row["Trip Duration"]), 60)
    print(f"\n  Longest single trip : {longest_mins}m {longest_secs}s")
    if "Start Station" in df.columns and "End Station" in df.columns:
        print(f"    From : {longest_row['Start Station']}")
        print(f"    To   : {longest_row['End Station']}")


def main():
    """Run the main program loop."""
    while True:
        city, month, day = get_filters()
        df = load_data(city, month, day)

        if df.empty:
            print("\n  No data found for these filters. Try a different month or day.")
        else:
            time_stats(df)
            station_stats(df)
            trip_duration_stats(df)
            user_stats(df)
            additional_stats(df)
            display_raw_data(df)

        # ask if they want to go again
        while True:
            raw = input(
                "\nWould you like to restart with different filters? Enter 'yes' or 'no': "
            ).strip().lower()
            if raw in ("yes", "no"):
                break
            print("  Please enter 'yes' or 'no'.")

        if raw != "yes":
            print("\n  Thanks for using the bikeshare explorer. Goodbye!\n")
            break


if __name__ == "__main__":
    main()