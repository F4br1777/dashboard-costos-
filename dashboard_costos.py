# dashboard_costos.py
# Versión con login (usuario: administrador / contraseña: 12345)
# Tema: Hospital / Clean Dark Blue (estilo Nº6)
import os, sys, threading, webbrowser
import pandas as pd
from dash import Dash, dcc, html, Input, Output, State, dash_table, ctx
import plotly.express as px

DATAFILE = "Nomina_Procesada.xlsx"
SHEET = "Nomina_Procesada"

def resource_path_external(relative_path):
    if getattr(sys, "frozen", False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, relative_path)

def load_data(path=None):
    path = path or resource_path_external(DATAFILE)
    if not os.path.exists(path):
        raise FileNotFoundError(f"No se encontró '{DATAFILE}' en: {path}. Coloca el archivo en la misma carpeta que el exe/script.")
    df = pd.read_excel(path, sheet_name=SHEET)
    df.columns = [str(c).strip() for c in df.columns]
    # Normalizaciones
    if "COSTO_TOTAL_SUELDOS" not in df.columns:
        for c in df.columns:
            if str(c).upper().replace(" ", "_") == "COSTO_TOTAL_SUELDOS":
                df = df.rename(columns={c: "COSTO_TOTAL_SUELDOS"})
                break
    df["CentroNombre"] = df.get("CentroNombre", df.get("Centro", "")).fillna("Sin Centro")
    df["CUIL"] = df["CUIL"].astype(str).fillna("")
    df["COSTO_TOTAL_SUELDOS"] = pd.to_numeric(df["COSTO_TOTAL_SUELDOS"], errors="coerce").fillna(0)
    df["RemuneracionTotal"] = pd.to_numeric(df.get("RemuneracionTotal", df.columns[0] if len(df.columns)>0 else []), errors="coerce").fillna(0)
    return df

# carga inicial (para dropdowns y columnas)
df_global = load_data()

# crea la app Dash
app = Dash(__name__, suppress_callback_exceptions=True)
server = app.server

# ---------------- Paleta Hospital / Clean Dark Blue ----------------
ACCENT = "#66D1FF"         # acento celeste
BG = "#0C1117"             # fondo principal
CARD_BG = "#141B23"        # tarjetas / panels
PANEL_BG = "#1C252F"       # fondo de gráficos y paneles ligeramente más claro
TABLE_CELL_BG = "#162029"  # celdas de tabla
TABLE_HEADER_BG = "#0f2a36"
TEXT = "#DDE6EE"           # texto principal suave
MUTED = "#9fb6d6"          # texto secundario

# ---------- Estilos globales ----------
GLOBAL_STYLE = {
    "fontFamily": "Inter, Arial, sans-serif",
    "backgroundColor": BG,
    "color": TEXT,
    "padding": "18px",
    "minHeight": "100vh",
}

CARD_STYLE = {
    "background": f"linear-gradient(180deg, {CARD_BG} 0%, #0f171c 100%)",
    "border": "1px solid rgba(255,255,255,0.04)",
    "boxShadow": "0 6px 18px rgba(3,8,15,0.6)",
    "borderRadius": "10px",
    "padding": "14px",
    "marginBottom": "12px",
}

H1_STYLE = {"margin": "0", "fontSize": "20px", "fontWeight": "700", "color": TEXT}
DETAIL_TITLE_STYLE = {"color": "#FFFFFF", "marginBottom": "8px", "fontWeight": "700"}

# ---------- Layouts: login y main ----------
def login_layout():
    return html.Div([
        html.Div([
            html.Div([
                html.H2("Acceso al Sistema", style={"marginBottom":"6px","color":TEXT}),
                html.P("Ingresá credenciales de Administrador.", style={"marginTop":"0","color":MUTED}),
                html.Label("Usuario", style={"fontSize":"13px","color":TEXT}),
                dcc.Input(id="input-username", type="text", placeholder="usuario...", persistence=False,
                          style={"width":"100%","padding":"10px","marginBottom":"8px","borderRadius":"8px",
                                 "border":"1px solid rgba(255,255,255,0.04)","background":CARD_BG,"color":TEXT}),
                html.Label("Contraseña", style={"fontSize":"13px","color":TEXT}),
                dcc.Input(id="input-password", type="password", placeholder="contraseña...", persistence=False,
                          style={"width":"100%","padding":"10px","marginBottom":"12px","borderRadius":"8px",
                                 "border":"1px solid rgba(255,255,255,0.04)","background":CARD_BG,"color":TEXT}),
                html.Button("Ingresar", id="btn-login", n_clicks=0,
                            style={"width":"100%","padding":"10px","borderRadius":"10px","border":"none",
                                   "cursor":"pointer","fontWeight":"700","background":ACCENT,"color":"#04242f","boxShadow":"0 8px 20px rgba(102,209,255,0.08)"}),
                html.Div(id="login-message", style={"marginTop":"10px","height":"20px","color":"#ffb4b4"})
            ], style={**CARD_STYLE, "maxWidth":"420px", "width":"100%"}),
            html.Div([
                html.H3("Dashboard de Costos", style={"marginTop":"0","color":TEXT}),
                html.P("Accedé con credenciales de administrador.", style={"color":MUTED})
            ], style={"marginLeft":"20px", "maxWidth":"480px"})
        ], style={"display":"flex","gap":"20px","alignItems":"center","justifyContent":"center","minHeight":"60vh", "width":"100%"}),
        html.Div(style={"position":"absolute","bottom":"18px","left":"18px","color":"#7f97a3","fontSize":"12px"}, children="Sistema interno — acceso restringido")
    ], style={"display":"flex","flexDirection":"column","alignItems":"center","justifyContent":"center","height":"100%","width":"100%","backgroundColor":BG})

def create_main_layout(df):
    # KPIs iniciales
    total_costs = df["COSTO_TOTAL_SUELDOS"].sum()
    avg_costs = df["COSTO_TOTAL_SUELDOS"].mean() if len(df)>0 else 0
    employees = df["CUIL"].nunique()

    return html.Div([
        html.Div([
            # Header + KPIs
            html.Div([
                html.Div([
                    html.H1("Dashboard de Costos", style=H1_STYLE),
                    html.Div("Nomina Procesada", style={"color":MUTED,"fontSize":"13px"})
                ], style={"display":"flex","flexDirection":"column"}),
                html.Div([
                    html.Div([
                        html.H4("Total Costos", style={"margin":"0","fontSize":"13px","color":MUTED}),
                        html.H3(f"${total_costs:,.2f}", id="kpi-total", style={"margin":"6px 0 0 0","color":TEXT})
                    ], style={**CARD_STYLE, "width":"30%","display":"inline-block","textAlign":"center","padding":"12px"}),
                    html.Div([
                        html.H4("Promedio / empleado", style={"margin":"0","fontSize":"13px","color":MUTED}),
                        html.H3(f"${avg_costs:,.2f}", id="kpi-avg", style={"margin":"6px 0 0 0","color":TEXT})
                    ], style={**CARD_STYLE, "width":"30%","display":"inline-block","textAlign":"center","padding":"12px","marginLeft":"1%"}),
                    html.Div([
                        html.H4("Empleados", style={"margin":"0","fontSize":"13px","color":MUTED}),
                        html.H3(f"{employees}", id="kpi-emp", style={"margin":"6px 0 0 0","color":TEXT})
                    ], style={**CARD_STYLE, "width":"30%","display":"inline-block","textAlign":"center","padding":"12px","marginLeft":"1%"}),
                ], style={"display":"flex","gap":"12px","alignItems":"center","marginTop":"12px","justifyContent":"flex-end"})
            ], style={"display":"flex","justifyContent":"space-between","alignItems":"center","width":"100%","marginBottom":"18px"}),

            # filtros + gráficos
            html.Div([
                html.Div([
                    html.Label("Buscar por nombre (texto parcial):", style={"color":MUTED}),
                    dcc.Input(id="input-nombre", type="text", placeholder="Escribí nombre o apellido...",
                              style={"width":"100%","padding":"8px","marginTop":"6px","borderRadius":"6px",
                                     "border":"1px solid rgba(255,255,255,0.04)","background":CARD_BG,"color":TEXT}),
                    html.Br(), html.Br(),
                    html.Label("Filtrar por Centro:", style={"color":MUTED}),
                    dcc.Dropdown(id="dropdown-centro", options=[{"label": c, "value": c} for c in sorted(df["CentroNombre"].unique())],
                                 multi=True, placeholder="Seleccioná centros...", style={"color":"#000"}),
                    html.Br(),
                    html.Button("Actualizar KPIs y gráficos", id="btn-refresh", n_clicks=0,
                                style={"padding":"8px 12px","borderRadius":"8px","border":"none","cursor":"pointer",
                                       "fontWeight":"700","background":ACCENT,"color":"#04242f","boxShadow":"0 8px 20px rgba(102,209,255,0.06)"})
                ], style={"width":"26%","display":"inline-block","verticalAlign":"top","paddingRight":"12px"}),
                html.Div([
                    dcc.Graph(id="bar-costos", config={"displayModeBar": False}),
                    dcc.Graph(id="pie-costos", config={"displayModeBar": False})
                ], style={"width":"72%","display":"inline-block","verticalAlign":"top"})
            ], style={"marginBottom":"18px"}),

            # detalle tabla
            html.H4("Detalle - Tabla interactiva", style=DETAIL_TITLE_STYLE),
            dash_table.DataTable(
                id="table-detalle",
                columns=[{"name":c,"id":c} for c in df.columns],
                data=df.to_dict("records"),
                page_size=15,
                filter_action="native",
                sort_action="native",
                style_table={"overflowX":"auto","backgroundColor":BG, "border":"none"},
                style_cell={
                    "backgroundColor": TABLE_CELL_BG,
                    "color": TEXT,
                    "border":"none",
                    "padding":"6px",
                    "textAlign":"left",
                    "whiteSpace": "nowrap",
                    "overflow": "hidden",
                    "textOverflow": "ellipsis"
                },
                style_header={
                    "backgroundColor": TABLE_HEADER_BG,
                    "color": "#ECFFFF",
                    "fontWeight":"700",
                    "borderBottom":"1px solid rgba(255,255,255,0.06)"
                },
                style_data_conditional=[
                    {"if": {"row_index": "even"}, "backgroundColor": "#15232a"},
                    {"if": {"row_index": "odd"}, "backgroundColor": TABLE_CELL_BG},
                    {"if": {"state": "active"}, "backgroundColor": ACCENT, "color": "#052024"},
                    {"if": {"state": "selected"}, "backgroundColor": "rgba(102,209,255,0.10)"},
                ],
            )
        ], style={"width":"100%","maxWidth":"1200px"})
    ], style={"width":"100%","display":"flex","justifyContent":"center","paddingTop":"18px","backgroundColor":BG})

# app layout básico: location, store para auth, y contenido dinámico
app.layout = html.Div([
    dcc.Location(id="url", refresh=False),
    dcc.Store(id="auth-store", storage_type="session"),  # mantiene login en la sesión del navegador
    html.Div(id="page-content", style={"height":"100%","width":"100%"})
], style=GLOBAL_STYLE)

# callback que muestra login o main según auth-store
@app.callback(
    Output("page-content", "children"),
    Input("auth-store", "data")
)
def render_page(auth_data):
    if auth_data and auth_data.get("user") == "administrador":
        # si está autenticado, mostrar layout principal
        return create_main_layout(df_global)
    else:
        return login_layout()

# ----------------- Callback de login corregido -----------------
@app.callback(
    Output("auth-store", "data"),
    Output("login-message", "children"),
    Input("btn-login", "n_clicks"),
    Input("input-password", "n_submit"),   # permite enviar con Enter en contraseña
    Input("input-username", "n_submit"),   # permite enviar con Enter en usuario
    State("input-username", "value"),
    State("input-password", "value"),
    prevent_initial_call=True
)
def do_login(btn_clicks, pwd_submit, user_submit, username, password):
    """
    Login más tolerante:
    - ignora mayúsculas/minúsculas en usuario
    - elimina espacios al principio/final
    - permite enviar con Enter (n_submit) además del botón
    """
    # credenciales fijas (solo para uso local/educativo)
    USER = "administrador"
    PWD = "12345"

    # detecta qué disparó el callback
    trigger_id = ctx.triggered_id if hasattr(ctx, "triggered_id") else None

    u = (username or "").strip().lower()
    p = (str(password) if password is not None else "").strip()

    # prints para debug (se ven en la consola/terminal donde ejecutás python)
    print(f"[DEBUG login] trigger={trigger_id} | username_raw={username!r} -> '{u}' | password_raw={password!r} -> '{p}'")

    if u == USER and p == PWD:
        # guarda el usuario en session storage y mensaje vacío (login OK)
        return {"user": USER}, ""
    else:
        return None, "Usuario o contraseña incorrectos."

# dashboard callbacks (se mantienen aunque el layout sea generado dinámicamente)
@app.callback(
    Output("bar-costos","figure"),
    Output("pie-costos","figure"),
    Output("table-detalle","data"),
    Output("kpi-total","children"),
    Output("kpi-avg","children"),
    Output("kpi-emp","children"),
    Input("input-nombre","value"),
    Input("dropdown-centro","value"),
    Input("btn-refresh","n_clicks")
)
def update_dashboard(input_nombre, centros_selected, n_clicks):
    df = load_data()
    if input_nombre:
        q = str(input_nombre).strip().lower()
        if "NombreApellido" in df.columns:
            df = df[df["NombreApellido"].astype(str).str.lower().str.contains(q)]
        else:
            # fallback: buscar en cualquier columna textual
            mask = pd.Series(False, index=df.index)
            for c in df.columns:
                mask = mask | df[c].astype(str).str.lower().str.contains(q, na=False)
            df = df[mask]
    if centros_selected and len(centros_selected)>0:
        df = df[df["CentroNombre"].isin(centros_selected)]
    total_costs = df["COSTO_TOTAL_SUELDOS"].sum()
    avg_costs = df["COSTO_TOTAL_SUELDOS"].mean() if len(df)>0 else 0
    employees = df["CUIL"].nunique()
    bar_df = df.groupby("CentroNombre", as_index=False)["COSTO_TOTAL_SUELDOS"].sum().sort_values("COSTO_TOTAL_SUELDOS", ascending=False)

    # gráficos con fondo azul oscuro y acento en celeste
    graph_bg = PANEL_BG if "PANEL_BG" in globals() else PANEL_BG  # seguridad
    # Bar chart
    fig_bar = px.bar(
        bar_df,
        x="CentroNombre",
        y="COSTO_TOTAL_SUELDOS",
        labels={"CentroNombre":"Centro","COSTO_TOTAL_SUELDOS":"Costo Total"},
        title="Costos por Centro",
        color_discrete_sequence=[ACCENT]
    )
    fig_bar.update_layout(
        xaxis_tickangle=-45,
        plot_bgcolor=graph_bg,
        paper_bgcolor=BG,
        font=dict(color=TEXT),
        margin=dict(t=40, b=40, l=40, r=20)
    )
    fig_bar.update_traces(marker_line_color='rgba(0,0,0,0)', marker_line_width=0)

    # Pie chart
    fig_pie = px.pie(
        bar_df,
        names="CentroNombre",
        values="COSTO_TOTAL_SUELDOS",
        title="Distribución de costos por centro",
        color_discrete_sequence=px.colors.sequential.Blues
    )
    fig_pie.update_layout(plot_bgcolor=graph_bg, paper_bgcolor=BG, font=dict(color=TEXT), margin=dict(t=40, b=20))
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')

    table_data = df.to_dict("records")
    return fig_bar, fig_pie, table_data, f"${total_costs:,.2f}", f"${avg_costs:,.2f}", f"{employees}"

def open_browser():
    webbrowser.open_new("http://127.0.0.1:8050")

if __name__ == "__main__":
    threading.Timer(1.5, open_browser).start()
    app.run(debug=False, port=8050, host="127.0.0.1")
