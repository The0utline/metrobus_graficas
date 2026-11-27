import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

metro = pd.read_csv("metrobus_limpio.csv")          # el archivo está junto a app.py
lineas = sorted(metro["linea"].unique())         # opciones del menú: las líneas que existen

app = Dash(__name__)
server = app.server

app.layout = html.Div([
    html.H1("Afluencia del Metrobus"),
    dcc.Dropdown(options=lineas, value=lineas[0], clearable=False, id="menu_linea"),
    html.Div([
        dcc.Graph(id="grafica_top"),
        dcc.Graph(id="grafica_anio"),
    ], style={"display": "flex", "flexWrap": "wrap"}),
])

@app.callback(
    Output("grafica_top", "figure"),
    Output("grafica_anio", "figure"),
    Input("menu_linea", "value"),
)
def actualizar(linea):
    datos = metro[metro["linea"] == linea]                 # solo la línea elegida

    top = (datos.groupby("dia_semana")["afluencia"].sum()
                .nlargest(10).sort_values().reset_index())
    fig1 = px.bar(top, x="afluencia", y="dia_semana", orientation="h",
                  title=f"Estaciones con más afluencia: {linea}")

    por_anio = datos.groupby("anio")["afluencia"].sum().reset_index()
    fig2 = px.line(por_anio, x="anio", y="afluencia", markers=True,
                   title=f"Afluencia por año: {linea}")
    return fig1, fig2

if __name__ == "__main__":
    app.run(debug=True)