# Proyecto de Analisis Exploratorio de Datos + Dashboard

Este proyecto tiene el único objetivo de empezar a jugar un poco con un dataset: limpiarlo, filtarlo, graficarlo, etc.
La idea es terminar con un dashboard web sencillo en el que podamos ver la info contenida en el dataset de manera limpia y ordenada.

El dataset que vamos a usar es uno ofrecido por el GCBA con información de cantidad de pasajeros que pasan por un molinete de subte,
separado por día, hora (intervalos de 15 min), línea, estación, molinete, medio de pago

Por el momento, todo esto corre de manera local. En caso de querer correr esto en tu PC, clonás este repo y hacés una de estas dos:

1. Con 'uv':
```bash
uv run streamlit run dash.py
```

2. Con '.venv':
```bash
python -m venv .venv

.venv\Scripts\activate

streamlit run dash.py
```

## Pequeña demostración del funcionamiento actual

![Vista previa general](./img/dashboard_gral_1.png)

![Vista previa general](./img/dashboard_gral_2.png)

![Vista con datos filtrados](./img/dashboard_filtro_1.png)

## Aclaraciones

Si bien la carga de datos, la limpieza de los dataframes, el merge de los mismos y todo lo que respecta a los datos está
hecho a mano por mí, el dashboard está hecho por Gemini mediante [Streamlit](https://streamlit.io/). La idea un poco era
aprovechar este primer intento para aprender las bases de un dash sencillo hecho con Streamlit, para poder replicarlo o
usarlo de inspiración para otros proyectos.

[Fuente de datos](https://data.buenosaires.gob.ar/ar/dataset/subte-viajes-molinetes/resource/9faf4137-63c9-4f15-848c-248c166b54ea)