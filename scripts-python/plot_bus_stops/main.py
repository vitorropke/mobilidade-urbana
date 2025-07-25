import geopandas as gpd

from generate_map import generate_map
from read_kml import read_kml


def main():
    data: gpd.GeoDataFrame = read_kml(filename='input.csv')
    # Select some points
    # data = data.loc[
    #     [
    #         'parada_Ida_Volta_Linha8',
    #         'parada_Ida_Volta_Linha12',
    #         'parada_Ida_Volta_Linha17',
    #         'parada_Ida_Volta_Linha19',
    #         'parada_Partage_Shopping',
    #         'parada_Rua_da_Pitomba_Volta0',
    #         'parada_Rua_Expedicionario_Claudionor_Amancio_de_Oliveira_Ida0',
    #         'parada_Rua_Francisca_da_Nobrega_Gurjel_Volta5',
    #         'parada_Rua_Sem_Nome_Jardim_das_Palmeiras_Ida0',
    #         'parada_Teatro_Municipal_Dix_Huit_Rosado'
    #     ]
    # ]
    generate_map(data=data, filename='output.pdf')


if __name__ == '__main__':
    main()
