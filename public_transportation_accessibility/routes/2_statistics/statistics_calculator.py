"""
This script processes trip data from multiple transportation scenarios and generates
statistical summaries for each
scenario. The summaries include mean, median, sum, maximum, and minimum travel and
wait times, along with the number of
trips per route. The results are saved as CSV files.

Key Features:
    - Process trip data and generates statistical summaries for transportation
    scenarios.
    - Calculates the mean, median, sum, maximum and minimum travel and wait times and
    trips per route.
    - Process scenarios A, B, C and D.
    - Outputs the statistics into CSV files for each scenario.

Dependency:
    - `pandas`: Used for data manipulation and processing.

Input Files:
    - `output_trips.csv.gz`: A compressed CSV file coming from MATSim, for each
    scenario, containing the following
      columns:
        - `person`: The person id.
        - `trip_number`: The trip number the person is taking.
        - `trip_id`: The trip id which is just a concatenation of `person` with
        `trip_number`.
        - `dep_time`: The person departure time.
        - `trav_time`: The time spent traveling, which also includes the `wait_time`.
        - `wait_time`: The time spent waiting for the public transportation.
        - `traveled_distance`: The distance traveled on the map.
        - `euclidean_distance`: The distance traveled in a straight line.
        - `main_mode` and `longest_distance_mode`: The mode with the longest distance
        traveled.
        - `modes`: Transportation modes used during the trip.
        - `start_activity_type`: The origin type. E.g.: `home`, `work`, `shop`, etc.
        - `end_activity_type`: The destination type. E.g.: `home`, `work`, `shop`, etc.
        - `start_facility_id`: The facility id if it is the origin of the trip.
        - `start_link`: The street id where the person departs.
        - `start_x`: The origin x coordinates.
        - `start_y`: The origin y coordinates.
        - `end_facility_id`: The facility id if it is the destination of the trip.
        - `end_link`: The street id where the person arrives.
        - `end_x`: The destination x coordinates.
        - `end_y`: The destination y coordinates.
        - `first_pt_boarding_stop`: First boarding point.
        - `last_pt_egress_stop`: Last egress point.

Output File:
    - `scenario_a.csv`, `scenario_b.csv`, `scenario_c.csv` and `scenario_d.csv`: CSV
    files, for each scenario,
      containing the following columns:
        - `route`: The name of the route.
        - `trav_time_mean`: The mean travel time of the route.
        - `wait_time_mean`: The mean wait time of the route.
        - `trav_time_median`: The median travel time of the route.
        - `wait_time_median`: The median wait time of the route.
        - `trav_time_sum`: The sum of all travel times of the route.
        - `wait_time_sum`: The sum of all waiting times of the route.
        - `max_trav_time_dep_time`: The departure time at which the maximum travel
        time of the route occurred.
        - `max_trav_time`: The maximum travel time of the route.
        - `min_trav_time_dep_time`: The departure time at which the minimum travel
        time of the route occurred.
        - `min_trav_time`: The minimum travel time of the route.
        - `max_trav_time_wait_time`: The departure time at which the maximum wait
        time of the route occurred.
        - `max_wait_time`: The maximum wait time of the route.
        - `min_trav_time_wait_time`: The departure time at which the minimum wait
        time of the route occurred.
        - `min_wait_time`: The minimum wait time of the route.
        - `trip_count`: The total number of trips of the route.
"""
from pathlib import Path

import pandas as pd
from pandas import DataFrame


def compute_seed_stats(file_path: Path, selected_columns: list[str]) -> tuple[
    DataFrame,
    float,
]:
    """Calcula estatísticas por par OD para uma semente e retorna também o % excluído
do filtro 'pt'."""
    data: DataFrame = pd.read_csv(
        file_path, sep=';', usecols=selected_columns,
    )
    total_trips: int = len(data)

    # Considers only trips in which public transport 'pt' predominates.
    filtered_data: DataFrame = data[data['longest_distance_mode'] == 'pt'].drop(
        columns='longest_distance_mode',
    ).reset_index(
        drop=True,
    )
    excluded_pct = (
        ((total_trips - len(
            filtered_data,
        )) / total_trips) * 100.0 if total_trips else 0.0
    )

    # hh:mm:ss to minutes.
    filtered_data['trav_time'] = (
        pd.to_timedelta(
            filtered_data['trav_time'],
        ).dt.total_seconds() / 60.0
    )
    filtered_data['wait_time'] = (
        pd.to_timedelta(
            filtered_data['wait_time'],
        ).dt.total_seconds() / 60.0
    )

    # Remove the time component ' hh:mm:ss' from the person id.
    filtered_data['route'] = filtered_data['person'].str[:-9]

    grouped = filtered_data.groupby('route')

    stats_df = pd.DataFrame({
        'trav_time_mean': grouped['trav_time'].mean(),
        'wait_time_mean': grouped['wait_time'].mean(),
        'trav_time_median': grouped['trav_time'].median(),
        'wait_time_median': grouped['wait_time'].median(),
        'trav_time_sum': grouped['trav_time'].sum(),
        'wait_time_sum': grouped['wait_time'].sum(),
        'max_trav_time': grouped['trav_time'].max(),
        'min_trav_time': grouped['trav_time'].min(),
        'max_wait_time': grouped['wait_time'].max(),
        'min_wait_time': grouped['wait_time'].min(),
        'trip_count': grouped.size(),
    })
    return stats_df, excluded_pct


def summarize_scenario(
    seeds: list[str],
    base_dir: Path,
    scenario: str,
    selected_columns: list[str],
) -> tuple[
    DataFrame,
    float,
]:
    """Agrega as 5 sementes de um cenário pela média por par OD."""
    seed_dfs = []
    excluded_pcts = []

    for seed in seeds:
        df, excl_pct = compute_seed_stats(
            file_path=base_dir / seed / scenario / 'output_trips.csv.gz',
            selected_columns=selected_columns,
        )
        seed_dfs.append(df)
        excluded_pcts.append(excl_pct)

    mean_df = pd.concat(objs=seed_dfs).groupby(level=0).mean()
    mean_excluded_pct = sum(excluded_pcts) / len(excluded_pcts)
    return mean_df, mean_excluded_pct


def main() -> None:
    scenarios: list[str] = [
        'scenario_a',
        'scenario_b',
        'scenario_c',
        'scenario_d',
        'scenario_e',
    ]
    seeds: list[str] = ['4711', '4712', '4713', '4714', '4715']
    base_dir: Path = Path('../1_matsim_outputs')
    selected_columns: list[str] = [
        'person',
        'trav_time',
        'wait_time',
        'longest_distance_mode',
    ]
    for scenario in scenarios:
        summary_df, excluded_pct = summarize_scenario(
            seeds=seeds,
            base_dir=base_dir,
            scenario=scenario,
            selected_columns=selected_columns,
        )
        summary_df.to_csv(path_or_buf=f'{scenario}.csv', index_label='route')
        print(
            f"{scenario}: excluídas (não-pt) = {excluded_pct:.2f}% | " f"mediana "
            f"trav_time = "
            f"{summary_df['trav_time_median'].median():.2f} min | " f"mediana "
            f"wait_time = "
            f"{summary_df['wait_time_median'].median():.2f} min",
        )


if __name__ == '__main__':
    main()
