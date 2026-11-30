import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

metro = pd.read_csv("metrobus_limpio.csv")          # el archivo está junto a app.py
lineas = sorted(metro["linea"].unique())         # opciones del menú: las líneas que existen

app = Dash(__name__)       # Dash carga automáticamente los CSS dentro de assets/ (ej. estilo.css)
server = app.server

columna_top = "estacion" if "estacion" in metro.columns else "dia_semana"
titulo_top = "Top 10 estaciones con más afluencia" if columna_top == "estacion" else "Días con más afluencia"

app.layout = html.Div([
    html.Div(html.H2("Afluencia del Metrobús de la CDMX"), className="encabezado"),
    html.Div([
        html.Div([
            html.Label("Elige una línea"),
            dcc.Dropdown(options=lineas, value=lineas[0], clearable=False, id="menu_linea"),
            html.H3(id="total"),
        ], className="tarjeta"),
        html.Div([
            html.Div(dcc.Graph(id="grafica_top"), className="tarjeta"),
            html.Div(dcc.Graph(id="grafica_anio"), className="tarjeta"),
        ], className="fila"),
    ], className="contenido"),
])

@app.callback(
    Output("grafica_top", "figure"),
    Output("grafica_anio", "figure"),
    Output("total", "children"),
    Input("menu_linea", "value"),
)
def actualizar(linea):
    datos = metro[metro["linea"] == linea]                 # solo la línea elegida

    top = (datos.groupby(columna_top)["afluencia"].sum()
                .nlargest(10).sort_values().reset_index())
    fig1 = px.bar(
        top,
        x="afluencia",
        y=columna_top,
        orientation="h",
        title=f"{titulo_top}: {linea}",
    )

    por_anio = datos.groupby("anio")["afluencia"].sum().reset_index()
    fig2 = px.line(
        por_anio,
        x="anio",
        y="afluencia",
        markers=True,
        title=f"Afluencia por año: {linea}",
    )

    total = f"Afluencia total de la línea: {datos['afluencia'].sum():,} personas"
    return fig1, fig2, total

if __name__ == "__main__":
    app.run(debug=True)      # para que otras computadoras de la red lo abran: app.run(host="0.0.0.0")