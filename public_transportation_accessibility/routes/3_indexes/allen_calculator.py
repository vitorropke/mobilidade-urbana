"""
This script calculates Allen et al.'s accessibility index for different public
transportation scenarios based on
statistical travel time data.
It reads travel time data from CSV files, processes the data to compute accessibility
indices, and outputs the results
to CSV files.

Key Features:
    - Calculates accessibility indices using the mean, median, and sum of travel
    times per route and stop.
    - Processes multiple scenarios and saves the results separately for each scenario.
    - Outputs the results in CSV format.

Equation:
    The accessibility index is computed using the following equation, as defined by
    Allen et al. (1993):

    begin{equation}
        A_i = frac{1}{n-1} times sum_j^n c_{ij}
    end{equation}

    begin{itemize}
        item $A_i$: Accessibility of zone $i$.
        item $c_{ij}$: Cost incurred to move between zones $i$ and $j$.
        item $n$: Number of points used in the calculation.
    end{itemize}

Reference:
    Allen, W., Liu, D., Singer, S., 1993. Accessibility measures of U.S. metropolitan
    areas. Transportation Research Part
    B: Methodological 27, 439–449.
    URL:https://linkinghub.elsevier.com/retrieve/pii/0191261593900164,
    doi:10.1016/0191-2615(93)90016-4.

Dependency:
    - `pandas`: Used for data manipulation and processing.

Input Files:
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

Output Files:
    - `scenario_a.csv`, `scenario_b.csv`, `scenario_c.csv` and `scenario_d.csv` for
    the 'allen/by_route/' and
      'allen/by_stop/' directories, containing the following columns:
        - `route` or `stop`: The name of the route or the name of the bus stop,
        respectively.
        - `accessibility_using_mean`: The accessibility value using the mean statistics.
        - `accessibility_using_median`: The accessibility value using the median
        statistics.
        - `accessibility_using_sum`: The accessibility value using the sum statistics.
"""
from pathlib import Path

import pandas as pd
from pandas import DataFrame, Series
from scipy import stats


def load_od_medians(file_path: Path, selected_columns: list[str]) -> Series:
    """Lê output_trips, filtra modo 'pt' e retorna a mediana de tempo (min) por par 
    OD."""

    data = pd.read_csv(filepath_or_buffer=file_path, sep=';', usecols=selected_columns)

    # Considers only trips in which public transport 'pt' predominates.
    filtered_data: DataFrame = data[data['longest_distance_mode'] == 'pt'].drop(
        columns='longest_distance_mode',
    ).reset_index(
        drop=True,
    )

    # hh:mm:ss to minutes.
    filtered_data['trav_time'] = (
        pd.to_timedelta(arg=filtered_data['trav_time']).dt.total_seconds() / 60.0
    )

    # Remove the time component ' hh:mm:ss' from the person id.
    filtered_data['od_pair'] = filtered_data['person'].str[:-9]

    # Separate origin and destination from the  OD pair.
    filtered_data[['origin', 'destination']] = filtered_data['od_pair'].str.split(
        pat=' ',
        expand=True,
    )

    # Calculate median by OD pair.
    return filtered_data.groupby(by=['origin', 'destination'], as_index=False)[
        'trav_time'
    ].median()


def calculate_by_origin(od_medians: Series, n_points: int) -> Series:
    """Calcula a Eq. (2) por nó de origem: tempo mediano médio (min) para alcançar os
    outros 9 nós."""
    return od_medians.groupby('origin')['trav_time'].sum() / (n_points - 1)


def summarize_scenario(
    runs: dict[str, Series],
    n_points: int,
    seeds: list[str],
) -> DataFrame:
    """Agrega as 5 sementes de um cenário em média e IC 95% (em minutos) por nó de
    origem."""
    seed_series = [
        calculate_by_origin(od_medians=runs[seed], n_points=n_points).rename(seed) for
        seed in seeds]
    matrix = pd.concat(seed_series, axis=1)
    mean = matrix.mean(
        axis=1,
    )
    ci95 = matrix.sem(axis=1) * stats.t.ppf(0.975, df=len(seeds) - 1)

    return DataFrame({
        'mean_allen_min': mean, 'ci95': ci95.fillna(
            0.0,
        ),
    })


def main() -> None:
    scenarios = [
        'scenario_a',
        'scenario_b',
        'scenario_c',
        'scenario_d',
        'scenario_e',
    ]
    base_dir: Path = Path('../1_matsim_outputs')
    selected_columns: list[str] = ['person', 'trav_time', 'longest_distance_mode']
    n_points: int = 10
    seeds: list[str] = ['4711', '4712', '4713', '4714', '4715']
    out_dir: Path = Path('allen')
    out_dir.mkdir(parents=True, exist_ok=True)
    for scenario in scenarios:
        runs = {seed: load_od_medians(
            file_path=base_dir / seed / scenario / 'output_trips.csv.gz',
            selected_columns=selected_columns,
        ) for seed in seeds}
        summary = summarize_scenario(runs=runs, n_points=n_points, seeds=seeds)
        summary.to_csv(
            out_dir / f'{scenario}.csv',
            index_label='origin',
        )
        print(
            f'{scenario}: média geral (Eq. 2) = '
            f'{summary["mean_allen_min"].mean():.2f} min',
        )


if __name__ == '__main__':
    main()
