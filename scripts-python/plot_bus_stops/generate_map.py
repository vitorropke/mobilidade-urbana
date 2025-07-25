import contextily as cx
import geopandas as gpd
import matplotlib as mpl

from matplotlib import pyplot as plt
from matplotlib.axes import Axes

mpl.rcParams['font.family'] = ['Times New Roman']
mpl.rcParams['font.size'] = 7


def generate_map(data: gpd.GeoDataFrame, filename: str):
    # Put points (bus stops)
    axis: Axes = data.plot(figsize=(9, 9))

    # Position the map limits
    axis.set_xlim(left=-37.40, right=-37.28)
    axis.set_ylim(bottom=-5.25, top=-5.11)

    # Put axis labels
    axis.set_xlabel(xlabel='Longitude')
    axis.set_ylabel(ylabel='Latitude')

    # Put a map in the background
    cx.add_basemap(ax=axis, zoom=14, source=cx.providers.CartoDB.PositronNoLabels, crs=data.crs)

    # Save figure
    plt.tight_layout()
    plt.savefig(fname=filename, transparent=True, bbox_inches='tight')
