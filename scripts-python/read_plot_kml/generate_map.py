import contextily as cx
import matplotlib as mpl
import numpy as np

from geopandas import GeoDataFrame
from matplotlib import pyplot as plt
from matplotlib.axes import Axes
from matplotlib.lines import Line2D

mpl.rcParams['font.family'] = ['Times New Roman']
mpl.rcParams['font.size'] = 7


def generate_map(data: GeoDataFrame, filename: str):
    colors: np.ndarray[np.ndarray[np.float64]] = mpl.colormaps['Dark2'].resampled(len(data)).colors
    line_styles: list[str | tuple] = ['solid', 'dotted', 'solid', 'dotted', 'solid', 'dotted', 'solid', 'dotted',
                                      'solid', 'dotted', 'solid', 'dotted', 'solid', 'dotted', 'solid', 'dotted']

    # Put lines (routes)
    axis: Axes = data.plot(color=colors, figsize=(9, 9), linestyle=line_styles)

    # Position the map limits
    axis.set_xlim(left=-37.40, right=-37.28)
    axis.set_ylim(bottom=-5.25, top=-5.11)

    # Put legend
    legend_handles: list[Line2D] = [Line2D(xdata=[0], ydata=[0], color=colors[i], linestyle=line_styles[i], label=name)
                                    for i, name in enumerate(data.index.values)]
    axis.legend(handles=legend_handles)

    # Put axis labels
    axis.set_xlabel(xlabel='Longitude')
    axis.set_ylabel(ylabel='Latitude')

    # Put a map in the background
    cx.add_basemap(ax=axis, zoom=14, source=cx.providers.CartoDB.PositronNoLabels, crs=data.crs)

    # Save figure
    plt.tight_layout()
    plt.savefig(fname=filename, transparent=True, bbox_inches='tight')
