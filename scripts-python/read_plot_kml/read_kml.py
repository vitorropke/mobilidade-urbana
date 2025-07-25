import fiona
import geopandas as gpd

fiona.drvsupport.supported_drivers['KML']: dict[str, str] = 'rw'


def read_kml(filename: str) -> gpd.GeoDataFrame:
    data: gpd.GeoDataFrame = gpd.read_file(filename=filename, driver='KML')
    data = data.set_index('Name')
    return data
