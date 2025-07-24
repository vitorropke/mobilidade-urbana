from geopandas import GeoDataFrame

from generate_map import generate_map
from read_kml import read_kml


def main():
    data: GeoDataFrame = read_kml(filename='input.kml')
    generate_map(data=data, filename='output.pdf')


if __name__ == '__main__':
    main()
