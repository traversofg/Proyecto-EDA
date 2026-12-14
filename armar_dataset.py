"""
Arma el dataset maestro a partir de los CSV de molinetes del GCBA.

Lee todos los CSV de una carpeta, corrige las diferencias de formato entre
archivos (comillas, ';;' al final de línea, encoding), agrupa los pasajeros
por fecha, hora, línea y estación, y guarda todo junto en un parquet.

Uso:
    uv run armar_dataset.py
    uv run armar_dataset.py --datos otra_carpeta --salida otro.parquet
"""

import argparse
import io
from pathlib import Path

import pandas as pd


def leer_csv(archivo: Path) -> pd.DataFrame:
    """ Lee un CSV del GCBA normalizando las diferencias de formato entre meses """
    try:
        texto = archivo.read_text(encoding='utf-8-sig')
    except UnicodeDecodeError:
        texto = archivo.read_text(encoding='latin1')

    lineas_limpias = []
    for linea in texto.splitlines():
        # Algunos meses tienen ';;' de más al final de cada línea
        if linea.endswith(';;'):
            linea = linea[:-2]
        # y otros traen cada línea entera entre comillas
        if linea.startswith('"') and linea.endswith('"'):
            linea = linea[1:-1]
        lineas_limpias.append(linea)

    return pd.read_csv(io.StringIO('\n'.join(lineas_limpias)), sep=';', dtype={'MOLINETE': str})


def limpiar_df(df: pd.DataFrame) -> pd.DataFrame:
    """ Pasa la fecha a datetime, recorta la hora a HH:MM y suma los molinetes de cada estación """
    df['FECHA'] = pd.to_datetime(df['FECHA'], format='%d/%m/%Y', dayfirst=True)
    df['HORA'] = df['DESDE'].str.rsplit(':', n=1).str[0]

    df_agrupado = df.groupby(
        ['FECHA', 'HORA', 'LINEA', 'ESTACION'],
        as_index=False
    )['pax_TOTAL'].sum()

    return df_agrupado.sort_values(by=['FECHA', 'HORA', 'LINEA'])


def armar_dataset(carpeta: Path) -> pd.DataFrame:
    archivos = sorted(carpeta.glob('*.csv'))
    if not archivos:
        raise FileNotFoundError(
            f'No hay CSV en {carpeta}. Descargalos de '
            'https://data.buenosaires.gob.ar/ar/dataset/subte-viajes-molinetes'
        )

    partes = []
    for archivo in archivos:
        print(f'Procesando {archivo.name}')
        partes.append(limpiar_df(leer_csv(archivo)))

    return pd.concat(partes, ignore_index=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument('--datos', type=Path, default=Path('datos_molinetes'),
                        help='carpeta con los CSV (default: datos_molinetes)')
    parser.add_argument('--salida', type=Path, default=Path('master_dataset.parquet'),
                        help='archivo parquet de salida (default: master_dataset.parquet)')
    args = parser.parse_args()

    df = armar_dataset(args.datos)
    df.to_parquet(args.salida)
    print(f'{len(df):,} filas guardadas en {args.salida}')


if __name__ == '__main__':
    main()
