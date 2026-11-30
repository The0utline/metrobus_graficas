import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

metro = pd.read_csv("metrobus_limpio.csv")
metro["anio"] = pd.to_numeric(metro["anio"], errors="coerce")
metro = metro.dropna(subset=["anio", "linea", "dia_semana", "afluencia"]).copy()
metro["anio"] = metro["anio"].astype(int)
metro["linea"] = metro["linea"].astype(str).str.strip()
metro["dia_semana"] = metro["dia_semana"].astype(str).str.strip()

lineas = sorted(metro["linea"].unique())
anios = sorted(metro["anio"].unique())
anio_inicial = 2025 if 2025 in anios else anios[-1]

app = Dash(__name__)
server = app.server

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
            html.Label("Filtra por día de la semana"),
            dcc.Checklist(id="check_dias", value=[]),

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
    Output("check_dias", "options"),
    Output("check_dias", "value"),
    Input("menu_linea", "value"),
)
def actualizar_dias(linea):
    dias_linea = sorted(metro[metro["linea"] == linea]["dia_semana"].unique())
    return dias_linea, dias_linea


@app.callback(
    Output("grafica_top", "figure"),
    Output("grafica_anio", "figure"),
    Output("total", "children"),
    Input("menu_linea", "value"),
    Input("radio_anio", "value"),
    Input("check_dias", "value"),
)
def actualizar(linea, anio_seleccionado, dias_elegidos):
    anio_elegido = int(anio_seleccionado) if anio_seleccionado is not None else int(anio_inicial)

    datos_linea = metro[metro["linea"] == linea]
    if dias_elegidos:
        datos_linea = datos_linea[datos_linea["dia_semana"].isin(dias_elegidos)]
    else:
        datos_linea = datos_linea.iloc[0:0]

    datos_anio = datos_linea[datos_linea["anio"] == anio_elegido]

    top = (
        datos_anio.groupby("dia_semana")["afluencia"]
        .sum()
        .nlargest(10)
        .sort_values()
        .reset_index()
    )
    fig1 = px.bar(
        top,
        x="afluencia",
        y="dia_semana",
        orientation="h",
        title=f"Afluencia por día ({anio_elegido}): {linea}",
    )

    por_anio = datos_linea.groupby("anio")["afluencia"].sum().reset_index()
    fig2 = px.line(
        por_anio,
        x="anio",
        y="afluencia",
        markers=True,
        title=f"Afluencia por año (selección de días): {linea}",
    )

    total_num = int(datos_anio["afluencia"].sum())
    total = f"Afluencia total ({anio_elegido}): {total_num:,} personas"
    return fig1, fig2, total


if __name__ == "__main__":
    app.run(debug=True)