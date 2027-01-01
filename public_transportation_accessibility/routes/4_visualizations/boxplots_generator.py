"""
This script provides functions to read CSV files containing accessibility and travel
statistics for different
transportation scenarios, process the data, and generate boxplot visualizations. It
is designed to handle four
scenarios (A, B, C, D) and create plots comparing accessibility metrics and travel
times across these scenarios.

Key Features:
    - Plots the data from Allen et al.'s index for each scenario.
    - Plots the data from Bracarense and Ferreira's index for each scenario.
    - Plots the statistics for each scenario.

Dependencies:
    - `matplotlib`: Used for plotting and saving the visualizations.
    - `pandas`: Used for data manipulation and processing.

Input Files:
    - `scenario_a.csv`, `scenario_b.csv`, `scenario_c.csv` and `scenario_d.csv` from
    `../2_statistics` directory: CSV
      files, for each scenario, containing the following columns:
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
    - `scenario_a.csv`, `scenario_b.csv`, `scenario_c.csv` and `scenario_d.csv` from
    `../3_indexes/allen/by_route` and
      `../3_indexes/allen/by_stop`directories: CSV files, for each scenario,
      containing the following columns:
        - `route` or `stop`: The name of the route or the name of the bus stop,
        respectively.
        - `accessibility_using_mean`: The accessibility value using the mean statistics.
        - `accessibility_using_median`: The accessibility value using the median
        statistics.
        - `accessibility_using_sum`: The accessibility value using the sum statistics.
    - `scenario_a.csv`, `scenario_b.csv`, `scenario_c.csv` and `scenario_d.csv` from
    `../3_indexes/brac_and_ferr`
      directory: CSV files, for each scenario, containing the following columns:
        - `route`: The name of the route.
        - `accessibility`: The accessibility value of the route.

Output Files:
    - `allen_boxplot.pdf`: Contains the boxplots of the four scenarios grouped by
    mean, median and sum, which are also
      grouped by route and stop.
    - `brac_and_ferr_boxplot.pdf`: Contains the boxplots of the four scenarios.
    - `statistics_boxplot.pdf`: Contains the boxplots of the statistics (`Average
    trip`, `Median trip`, `Average wait`,
      `Median wait`, `Longest trip`, `Shortest trip`, `Longest wait`, `Shortest
      wait`) grouped by the scenarios.
"""
import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
from pandas import DataFrame

mpl.rcParams['font.family'] = ['Times New Roman']
mpl.rcParams['font.size'] = 7


def read_csvs(
    file_path: str,
    index: str,
    scenario_names: list[str],
    selected_columns: list[str] | None = None,
) -> list[DataFrame]:
    return [pd.read_csv(
        filepath_or_buffer=f'{file_path}/{name}.csv',
        index_col=index,
        usecols=selected_columns,
    ) for name in scenario_names]


def plot_allen_all(
    scenario_names: list[str],
    scenario_labels: list[str],
    file_name: str,
) -> None:
    """Figura 6: Eq. (2) por nó de origem, em minutos."""
    plt.figure()
    scenarios = read_csvs(
        file_path='../3_indexes/allen', index='origin', scenario_names=scenario_names,
    )

    plt.boxplot(
        x=[scenario['mean_allen_min'] for scenario in scenarios],
        orientation='horizontal',
        tick_labels=scenario_labels, )
    plt.gca().invert_yaxis()
    plt.xlabel('Mean door-to-door travel time (minutes)')

    plt.tight_layout()
    plt.savefig(file_name, transparent=True, bbox_inches='tight')
    plt.close()


def plot_brac_and_ferr(
    scenario_names: list[str],
    scenario_labels: list[str],
    file_name: str,
) -> None:
    """Figura 7: Eq. (3) normalizada entre 0 e 1 por nó de origem."""
    plt.figure()
    scenarios = read_csvs(
        file_path='../3_indexes/brac_and_ferr',
        index='origin',
        scenario_names=scenario_names, )

    plt.boxplot(
        x=[scenario['mean_accessibility'] for scenario in scenarios],
        orientation='horizontal',
        tick_labels=scenario_labels, showfliers=True, )
    plt.gca().invert_yaxis()
    plt.xlabel('Normalized accessibility index (0–1)')
    plt.xlim(-0.05, 1.05)

    plt.tight_layout()
    plt.savefig(file_name, transparent=True, bbox_inches='tight')
    plt.close()


def plot_statistics(
    scenario_names: list[str],
    scenario_labels: list[str],
    file_name: str,
) -> None:
    """Figura 8: Estatísticas de tempo total porta a porta (incluindo espera) e tempo de
    espera."""
    selected_columns = [
        'route',
        'trav_time_mean',
        'trav_time_median',
        'wait_time_mean',
        'wait_time_median',
        'max_trav_time',
        'min_trav_time',
        'max_wait_time',
        'min_wait_time',
    ]
    scenarios = read_csvs(
        file_path='../2_statistics',
        index='route',
        scenario_names=scenario_names,
        selected_columns=selected_columns,
    )
    scenarios = [scenario[selected_columns[1:]] for scenario in scenarios]

    statistics_labels = [
        'Total trip (mean)',
        'Total trip (median)',
        'Wait only (mean)',
        'Wait only (median)',
        'Total trip (max)',
        'Total trip (min)',
        'Wait only (max)',
        'Wait only (min)',
    ]
    maximum_value = pd.concat(scenarios).max().max()

    fig, axs = plt.subplots(nrows=3, ncols=2, sharey=True)
    axes_flat = axs.flat

    for idx, sc in enumerate(scenarios):
        ax = axes_flat[idx]
        ax.boxplot(x=sc, orientation='horizontal', tick_labels=statistics_labels)
        ax.set(
            title=scenario_labels[idx],
            xlim=(-0.05 * maximum_value, maximum_value * 1.05),
        )
        ax.set_xlabel(
            'Time (minutes)',
        )
        # print(scenario_labels[idx])
        # print(
        #     sc[
        #         [
        #             'wait_time_mean', 'wait_time_median', 'trav_time_mean',
        #             'trav_time_median',
        #         ]
        #     ].describe(),
        # )
    # Oculta o 6º subplot vazio do grid 2x3
    axes_flat[5].set_visible(False)

    plt.tight_layout()
    plt.savefig(file_name, transparent=True, bbox_inches='tight')
    plt.close()


def main() -> None:
    scenario_names: list[str] = [
        'scenario_a',
        'scenario_b',
        'scenario_c',
        'scenario_d',
        'scenario_e',
    ]
    scenario_labels: list[str] = [
        'Scenario A',
        'Scenario B',
        'Scenario C',
        'Scenario D',
        'Scenario E',
    ]

    plot_allen_all(
        scenario_names=scenario_names,
        scenario_labels=scenario_labels,
        file_name='allen_boxplot.pdf',
    )

    plot_brac_and_ferr(
        scenario_names=scenario_names,
        scenario_labels=scenario_labels,
        file_name='brac_and_ferr_boxplot.pdf',
    )
    plot_statistics(
        scenario_names=scenario_names,
        scenario_labels=scenario_labels,
        file_name='statistics_boxplot.pdf',
    )


if __name__ == '__main__':
    main()
