import fiona
import geopandas as gpd

from geopandas import GeoDataFrame

fiona.drvsupport.supported_drivers['KML']: dict[str, str] = 'rw'


def read_kml(filename: str) -> GeoDataFrame:
    data: GeoDataFrame = gpd.read_file(filename=filename, driver='KML')
    return data
