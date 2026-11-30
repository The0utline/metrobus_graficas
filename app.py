import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

metro = pd.read_csv("metrobus_limpio.csv")          # el archivo está junto a app.py
lineas = sorted(metro["linea"].unique())         # opciones del menú: las líneas que existen
anios = sorted(metro["anio"].dropna().unique())  # años disponibles en el CSV

app = Dash(__name__)       # Dash carga automáticamente los CSS dentro de assets/ (ej. estilo.css)
server = app.server

col_estacion = "estacion" if "estacion" in metro.columns else "dia_semana"
etiqueta_item = "estación" if col_estacion == "estacion" else "día de la semana"

app.layout = html.Div([
    html.Div(html.H2("Afluencia del Metrobús de la CDMX"), className="encabezado"),
    html.Div([
        html.Div([
            html.Label("Elige una línea"),
            dcc.Dropdown(options=lineas, value=lineas[0], clearable=False, id="menu_linea"),

            html.Br(),
            html.Label("Elige un año"),
            dcc.RadioItems(
                options=[{"label": "Todos los años", "value": "TODOS"}]
                + [{"label": str(a), "value": a} for a in anios],
                value="TODOS",
                id="radio_anio",
            ),

            html.Br(),
            html.Label(f"Filtra por {etiqueta_item}"),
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
    opciones = sorted(metro[metro["linea"] == linea][col_estacion].dropna().unique())
    return opciones, opciones


@app.callback(
    Output("grafica_top", "figure"),
    Output("grafica_anio", "figure"),
    Output("total", "children"),
    Input("menu_linea", "value"),
    Input("radio_anio", "value"),
    Input("check_estaciones", "value"),
)
def actualizar(linea, anio, seleccion):
    datos = metro[metro["linea"] == linea]

    if seleccion:
        datos = datos[datos[col_estacion].isin(seleccion)]
    else:
        datos = datos.iloc[0:0]

    datos_anio = datos if anio == "TODOS" else datos[datos["anio"] == anio]

    top = (
        datos_anio.groupby(col_estacion)["afluencia"]
        .sum()
        .nlargest(10)
        .sort_values()
        .reset_index()
    )
    sufijo_anio = "Todos los años" if anio == "TODOS" else str(anio)
    fig1 = px.bar(
        top,
        x="afluencia",
        y=col_estacion,
        orientation="h",
        title=f"Top {etiqueta_item} ({sufijo_anio}): {linea}",
    )

    por_anio = datos.groupby("anio")["afluencia"].sum().reset_index()
    fig2 = px.line(
        por_anio,
        x="anio",
        y="afluencia",
        markers=True,
        title=f"Afluencia por año (selección de {etiqueta_item}): {linea}",
    )

    total_num = int(datos_anio["afluencia"].sum())
    total = f"Afluencia total ({sufijo_anio}): {total_num:,} personas"
    return fig1, fig2, total


if __name__ == "__main__":
    app.run(debug=True)      # para que otras computadoras de la red lo abran: app.run(host="0.0.0.0")