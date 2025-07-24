import contextily as cx
import matplotlib as mpl

from geopandas import GeoDataFrame
from matplotlib import pyplot as plt
from matplotlib.axes._axes import Axes
from matplotlib.lines import Line2D
from numpy import ndarray, float64

mpl.rcParams['font.family'] = ['Times New Roman']
mpl.rcParams['font.size'] = 7


def generate_map(data: GeoDataFrame, filename: str):
    colors: ndarray[ndarray[float64]] = mpl.colormaps['Dark2'].resampled(len(data)).colors
    line_styles: list[str | tuple] = ['solid', 'dotted', 'solid', 'dotted', 'solid', 'dotted', 'solid', 'dotted',
                                      'solid', 'dotted', 'solid', 'dotted', 'solid', 'dotted', 'solid', 'dotted']

    # Put lines (routes)
    axis: Axes = data.plot(color=colors, figsize=(9, 9), linestyle=line_styles)

    # Put legend
    legend_handles: list[Line2D] = [Line2D(xdata=[0], ydata=[0], color=colors[i], linestyle=line_styles[i], label=name)
                                    for i, name in enumerate(data['Name'].unique())]
    axis.legend(handles=legend_handles)

    # Put axis labels
    axis.set_xlabel(xlabel='Longitude')
    axis.set_ylabel(ylabel='Latitude')

    # Put a map in the background
    cx.add_basemap(ax=axis, zoom=14, source=cx.providers.CartoDB.PositronNoLabels, crs=data.crs)

    # Save figure
    plt.tight_layout()
    plt.savefig(fname=filename, bbox_inches='tight')
