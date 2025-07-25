"""
This script generates a heatmap using geographic scatter plot visualization from accessibility data.
The data is read from a CSV file containing geographical coordinates and accessibility indices.
The resulting heatmap is saved as a PDF file.

Key Features:
    - The map uses `carto-positron-nolabels` style for the base map.
    - Colors represent the accessibility indices using the `Plasma` color scale.
    - The map centers around a specific location with customizable zoom.
    - The layout is styled with minimal margins and a specific font family and size.

Input File:
    - `ingram_indexes.csv`: A CSV file containing the following columns:
        - `latitude`: The latitude of each data point.
        - `longitude`: The longitude of each data point.
        - `accessibility`: The accessibility index value for each location.

Output File:
    - `heatmap.pdf`: A PDF file containing the heatmap visualization.
"""
import contextily as cx
import geopandas as gpd
import matplotlib as mpl
import pandas as pd

from geopandas import GeoDataFrame
from matplotlib import pyplot as plt
from matplotlib.axes import Axes
from pandas import DataFrame

mpl.rcParams['font.family'] = ['Times New Roman']
mpl.rcParams['font.size'] = 7


def main() -> None:
    """
    Generates a heatmap from accessibility data and saves it as a PDF file.

    Returns:
        None
    """
    data: DataFrame = pd.read_csv(filepath_or_buffer='ingram_indexes.csv', index_col='stop')
    indexes: GeoDataFrame = gpd.GeoDataFrame(data=data, geometry=gpd.points_from_xy(data.longitude, data.latitude),
                                             crs='EPSG:4326')

    # Put points (bus stops)
    axis: Axes = indexes.plot(column='accessibility', cmap='plasma', legend=True, figsize=(9, 9),
                              legend_kwds={"label": "Accessibility"})

    # Position the map limits
    axis.set_xlim(left=-37.40, right=-37.28)
    axis.set_ylim(bottom=-5.25, top=-5.11)

    # Put axis labels
    axis.set_xlabel(xlabel='Longitude')
    axis.set_ylabel(ylabel='Latitude')

    # Put a map in the background
    cx.add_basemap(ax=axis, zoom=14, source=cx.providers.CartoDB.PositronNoLabels, crs=indexes.crs)

    # Save figure
    plt.tight_layout()
    plt.savefig(fname='heatmap.pdf', transparent=True, bbox_inches='tight')


if __name__ == '__main__':
    main()
