import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

metro = pd.read_csv("metrobus_limpio.csv")          # el archivo está junto a app.py
metro["anio"] = pd.to_numeric(metro["anio"], errors="coerce")
metro = metro.dropna(subset=["anio"]).copy()
metro["anio"] = metro["anio"].astype(int)

if "estacion" not in metro.columns:
    raise KeyError(
        "La columna 'estacion' no existe en metrobus_limpio.csv. "
        f"Columnas disponibles: {list(metro.columns)}"
    )

lineas = sorted(metro["linea"].dropna().unique())
anios = sorted(metro["anio"].unique())              # lista de enteros limpios, ej. [2023, 2024, 2025]
anio_inicial = 2025 if 2025 in anios else anios[-1]

app = Dash(__name__)
server = app.server

col_estacion = "estacion"
etiqueta_item = "estación"

app.layout = html.Div([
    html.Div(html.H2("Afluencia del Metrobús de la CDMX"), className="encabezado"),
    html.Div([
        html.Div([
            html.Label("Elige una línea"),
            dcc.Dropdown(options=lineas, value=lineas[0], clearable=False, id="menu_linea"),

            html.Br(),
            html.Label("Elige un año"),
            dcc.RadioItems(
                options=[{"label": str(a), "value": int(a)} for a in anios],
                value=int(anio_inicial),
                inline=True,
                id="radio_anio",
            ),

            html.Br(),
            html.Label("Filtra por estación"),
            dcc.Checklist(id="check_estaciones", value=[]),

            html.Hr(),
            html.H3(id="total"),
        ], className="tarjeta"),
        html.Div([
            html.Div(dcc.Graph(id="grafica_top"), className="tarjeta"),
            html.Div(dcc.Graph(id="grafica_anio"), className="tarjeta"),
        ], className="fila"),
    ], className="contenido"),
])


@app.callback(
    Output("check_estaciones", "options"),
    Output("check_estaciones", "value"),
    Input("menu_linea", "value"),
)
def actualizar_estaciones(linea):
    opciones = sorted(
        metro[metro["linea"] == linea][col_estacion]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
    )
    return opciones, opciones


@app.callback(
    Output("grafica_top", "figure"),
    Output("grafica_anio", "figure"),
    Output("total", "children"),
    Input("menu_linea", "value"),
    Input("radio_anio", "value"),
    Input("check_estaciones", "value"),
)
def actualizar(linea, anio_seleccionado, seleccion):
    anio_elegido = int(anio_seleccionado) if anio_seleccionado is not None else int(anio_inicial)

    datos_linea = metro[metro["linea"] == linea].copy()
    datos_linea[col_estacion] = datos_linea[col_estacion].astype(str).str.strip()

    if seleccion:
        datos_linea = datos_linea[datos_linea[col_estacion].isin(seleccion)]
    else:
        datos_linea = datos_linea.iloc[0:0]

    # Filtra estrictamente el año elegido (por ejemplo 2024 o 2025)
    datos_anio = datos_linea[datos_linea["anio"] == anio_elegido]

    top = (
        datos_anio.groupby(col_estacion)["afluencia"]
        .sum()
        .nlargest(10)
        .sort_values()
        .reset_index()
    )
    fig1 = px.bar(
        top,
        x="afluencia",
        y=col_estacion,
        orientation="h",
        title=f"Top estaciones ({anio_elegido}): {linea}",
    )

    por_anio = datos_linea.groupby("anio")["afluencia"].sum().reset_index()
    fig2 = px.line(
        por_anio,
        x="anio",
        y="afluencia",
        markers=True,
        title=f"Afluencia por año (selección de estaciones): {linea}",
    )

    total_num = int(datos_anio["afluencia"].sum())
    total = f"Afluencia total ({anio_elegido}): {total_num:,} personas"
    return fig1, fig2, total


if __name__ == "__main__":
    app.run(debug=True)