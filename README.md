# Pasajeros del subte de Buenos Aires

Pipeline y dashboard con los datos abiertos del GCBA sobre los molinetes del subte en 2024: cuántos pasajeros pasan por cada estación, línea y franja de 15 minutos.

![Vista general del dashboard](./img/dashboard_gral_1.png)

## Qué hace

1. **`armar_dataset.py`** toma los CSV mensuales del GCBA (más de 1 GB en total, unos 30 archivos) y los convierte en un único dataset de 2,2 millones de filas en formato parquet (3,4 MB). En el camino:
   - normaliza los formatos, que no son iguales todos los meses (algunos traen cada línea entre comillas, otros `;;` de más al final, y cambia el encoding);
   - suma los pasajeros de todos los molinetes de cada estación;
   - pasa las fechas a `datetime` y recorta los horarios a `HH:MM`.
2. **`dash.py`** es un dashboard en [Streamlit](https://streamlit.io/) que lee ese parquet y permite filtrar por rango de fechas, línea y estación.

Los notebooks (`primer_scratch.ipynb`, `merge.ipynb`) son la exploración inicial de la que salió el script.

## Cómo correrlo

Con [uv](https://docs.astral.sh/uv/):

```bash
uv run streamlit run dash.py
```

El repo ya incluye `master_dataset.parquet`, así que el dashboard funciona sin descargar nada. Para regenerarlo desde los datos crudos:

1. Descargá los CSV de 2024 de [Subte: viajes por molinetes](https://data.buenosaires.gob.ar/ar/dataset/subte-viajes-molinetes) en la carpeta `datos_molinetes/`.
2. Corré:

```bash
uv run armar_dataset.py
```

## Más capturas

![Vista general, segunda parte](./img/dashboard_gral_2.png)

![Vista con filtros aplicados](./img/dashboard_filtro_1.png)

## Notas

La carga, la limpieza y la unificación de los datos son mías. La interfaz del dashboard la armé con ayuda de Gemini, como forma de aprender Streamlit.

**Próximo paso:** que la descarga mensual de los datos y la regeneración del dataset corran solas con GitHub Actions, y publicar el dashboard en Streamlit Community Cloud.
