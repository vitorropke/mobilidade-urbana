"""
This script calculates Bracarense and Ferreira's accessibility indices for public
transportation trips based on travel
times. It processes trip data from MATSim, filters out irrelevant trips,
and calculates an accessibility score for each
route and outputs the results to CSV files.

Key Features:
    - Calculates accessibility indices using the travel time per route.
    - Processes multiple scenarios and saves the results separately for each scenario.
    - Outputs the results in CSV format.

Equation:
    The accessibility index is computed using the following equation, as defined by
    Bracarense and Ferreira (2018):

    \\begin{equation}
        A_{ij} = \\sum_j^n \\left(1 - \frac{T_{ij} - T_{min}}{T_{max} - T_{min}}\\right)
    \\end{equation}

    \\begin{itemize}
        \\item $A_{ij}$: Accessibility index from node $i$ to destinations $j$.
        \\item $T_{ij}$: Trip time from node $i$ to destination $j$, in minutes.
        \\item $T_{max}$: Maximum trip time from $i$ to $j$ for which the trip can be
        considered feasible for the user,
            in minutes.
        \\item $T_{min}$: Shortest trip time from $i$ to $j$ found in the analyzed
        transportation network, in minutes.
        \\item $n$: Number of key destinations of type $j$ for which the accessibility
        of node $i$ is analyzed.
    \\end{itemize}

Reference:
    Bracarense, L.d.S.F.P., Ferreira, J.O.N., 2018. Índice de acessibilidade para
    comparação dos modos de transporte
    privado e coletivo. urbe. Revista Brasileira de Gestão Urbana 10, 600–613.
    URL: https://www.scielo.br/scielo.php?script=sci_arttext&pid=S2175
    -33692018000300600&lng=pt&tlng=pt,
    doi:10.1590/2175-3369.010.003.ao08.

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

Output Files:
    - `scenario_a.csv`, `scenario_b.csv`, `scenario_c.csv` and `scenario_d.csv`
    containing the following columns:
        - `route`: The name of the route.
        - `accessibility`: The accessibility value of the route.
"""
from pathlib import Path

import pandas as pd
from pandas import DataFrame, Series
from scipy import stats


def load_od_medians(file_path: Path, selected_columns: list[str]) -> Series:
    data: DataFrame = pd.read_csv(
        filepath_or_buffer=file_path,
        sep=';',
        usecols=selected_columns,
    )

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


def calculate_accessibility(
    od_medians: Series,
    t_min: float,
    t_max: float,
    n_points: int,
) -> Series:
    df = od_medians.copy()

    df['score'] = (1.0 - ((df['trav_time'] - t_min) / (t_max - t_min))).clip(
        lower=0.0,
        upper=1.0,
    )

    return df.groupby('origin')['score'].sum() / n_points


def summarize_scenario(
    runs: dict[str, Series],
    t_min: float,
    t_max: float,
    n_points: int,
    seeds: list[str],
) -> DataFrame:
    """Agrega as 5 sementes de um cenário em média e IC 95% por origem."""
    seed_series = [
        calculate_accessibility(
            od_medians=runs[seed],
            t_min=t_min,
            t_max=t_max,
            n_points=n_points,
        ).rename(seed)
        for seed in seeds
    ]
    matrix = pd.concat(seed_series, axis=1)
    mean = matrix.mean(axis=1)
    ci95 = matrix.sem(axis=1) * stats.t.ppf(0.975, df=len(seeds) - 1)

    return DataFrame({'mean_accessibility': mean, 'ci95': ci95.fillna(0.0), })


def main() -> None:
    """
    Reads the `output_trips.csv` files for each scenario and calls the processing and
    calculating function.

    Returns:
        None
    """

    n_points: int = 9

    base_dir: Path = Path('../1_matsim_outputs')
    selected_columns: list[str] = ['person', 'trav_time', 'longest_distance_mode']
    seeds: list[str] = ['4711', '4712', '4713', '4714', '4715']
    scenarios: list[str] = [
        'scenario_a',
        'scenario_b',
        'scenario_c',
        'scenario_d',
        'scenario_e',
    ]
    all_runs = {
        scenario: {seed: load_od_medians(
            file_path=base_dir / seed / scenario / 'output_trips.csv.gz',
            selected_columns=selected_columns,
        ) for seed in seeds}
        for scenario in scenarios
    }

    t_min: float = min(
        float(df['trav_time'].min())
            for scenario_runs in all_runs.values()
            for df in scenario_runs.values()
    )
    t_max: float = 141.0  # The sum of the duration of the two longest routes.
    print(f'T_min global: {t_min:.4f} min | T_max fixo: {t_max} min')

    out_dir: Path = Path('brac_and_ferr')
    out_dir.mkdir(parents=True, exist_ok=True)
    for scenario in scenarios:
        summary = summarize_scenario(
            runs=all_runs[
                scenario
            ], t_min=t_min, t_max=t_max, n_points=n_points, seeds=seeds,
        )
        summary.to_csv(
            out_dir / f'{scenario}.csv', index_label='origin',
        )
        print(f'{scenario}: média geral = {summary["mean_accessibility"].mean():.4f}')


if __name__ == '__main__':
    main()
