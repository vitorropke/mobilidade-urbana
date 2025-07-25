import geopandas as gpd
import pandas as pd


def read_kml(filename: str) -> gpd.GeoDataFrame:
    data: pd.DataFrame = pd.read_csv(filepath_or_buffer=filename, index_col='point')
    return gpd.GeoDataFrame(data=data, geometry=gpd.points_from_xy(data.longitude, data.latitude), crs='EPSG:4326')
