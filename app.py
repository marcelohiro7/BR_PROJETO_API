import json
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output
import dash_bootstrap_components as dbc

# =============== CONFIGURAÇÃO DE DADOS ===============

# Lendo o arquivo GeoJSON globalmente (apenas uma vez)
file_path_geo = "scripts/BRASIL_SIMPLESJ.json"
with open(file_path_geo, "r", encoding="utf-8") as f:
    geojson = json.load(f)

# Extraindo propriedades do GeoJSON para DataFrame central
features = [f["properties"] for f in geojson["features"]]
df_geo_central = pd.DataFrame(features)

# =============== PALETA DE CORES ===============
BLUE_COLORSCALE = [
    "#ebf3fb", "#deebf7", "#d2e3f3", "#c6dbef", "#b3d2e9", "#9ecae1",
    "#85bcdb", "#6baed6", "#57a0ce", "#4292c6", "#3082be", "#2171b5", 
    "#1361a9", "#08519c", "#0b4083", "#08306b"
]
DEFAULT_BLUE = "#2171b5"
HIGHLIGHT_BLUE = "#08519c"

import requests

def load_dataset_data(dataset_name):
    # O arquivo de predição é baseado no CSV principal de homicídios totais
    file_path_pred = "relatorios/previsoes_2024.csv"
    
    # Lendo o dataset da API
    url = f"http://127.0.0.1:8000/api/datasets/{dataset_name}"
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()
    
    df_csv = pd.DataFrame(data["data"])
    df_csv = df_csv.rename(columns={"periodo": "período"})
    
    # Integrando as previsões de 2024 apenas se o dataset for homicidios_totais
    if dataset_name == "homicidios_totais" and os.path.exists(file_path_pred):
        df_pred = pd.read_csv(file_path_pred, sep=";", encoding="utf-8")
        uf_to_cod = df_csv.drop_duplicates("nome").set_index("nome")["cod"].to_dict()
        
        df_2024 = pd.DataFrame({
            "cod": df_pred["uf"].map(uf_to_cod),
            "nome": df_pred["uf"],
            "período": 2024,
            "valor": df_pred["previsao_2024"]
        })
        df_csv = pd.concat([df_csv, df_2024], ignore_index=True)
    
    return df_csv

# Listar os datasets disponíveis da API
opcoes_datasets = [
    "homicidios_totais",
    "homicidios-homens",
    "homicidios-mulheres",
    "suicidio-de-mulheres",
    "suicidios-de-homens",
    "suicidios"
]
default_dataset = "homicidios_totais"

# Inicialização com o dataset padrão
df_csv_inicial = load_dataset_data(default_dataset)
anos_disponiveis_inicial = sorted(df_csv_inicial["período"].unique())
ano_max_inicial = int(anos_disponiveis_inicial[-1])


# =============== INICIALIZANDO O DASH APP ===============
# Usando Tailwind via CDN para um visual premium
app = Dash(__name__, 
    external_stylesheets=[
        "https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css",
        dbc.themes.DARKLY 
    ],
    update_title="Carregando..."
)
app.title = "Dashboard Homicídios - Dark Mode"

# =============== LAYOUT DA PÁGINA ===============
app.layout = html.Div([

    html.Header([
        html.Div([
            html.Div([
                html.H1("Dashboard Brasileiro de Análise", className="text-3xl font-bold text-gray-100 tracking-tight"),
                html.P("Homicídios e Suicídios com análise histórica e preditiva AI", className="text-gray-400 text-sm mt-1")
            ], className="flex-grow"),
            
            # Filtros do Cabeçalho
            html.Div([
                # Filtro de Fonte (CSV)
                html.Div([
                    html.Label("Fonte de Dados:", className="text-gray-400 text-xs font-semibold mb-1 block uppercase tracking-wider"),
                    dcc.Dropdown(
                        id='fonte-dropdown',
                        options=[{'label': f.replace('_', ' ').replace('-', ' ').title(), 'value': f} for f in opcoes_datasets],
                        value=default_dataset,
                        clearable=False,
                        style={'backgroundColor': '#1e293b', 'color': 'black', 'border': '1px solid #334155'},
                        className="w-64 custom-dropdown"
                    )
                ], className="ml-4 flex-shrink-0"),

                # Filtro de Ano (Dropdown)
                html.Div([
                    html.Label("Ano:", className="text-gray-400 text-xs font-semibold mb-1 block uppercase tracking-wider"),
                    dcc.Dropdown(
                        id='ano-dropdown',
                        options=[{'label': f"{ano}{' (Projeção)' if ano == 2024 else ''}", 'value': ano} for ano in anos_disponiveis_inicial],
                        value=ano_max_inicial,
                        clearable=False,
                        style={'backgroundColor': '#1e293b', 'color': 'black', 'border': '1px solid #334155'},
                        className="w-32 custom-dropdown"
                    )
                ], className="ml-4 flex-shrink-0")
            ], className="flex flex-wrap md:flex-row gap-4")
        ], className="flex flex-col lg:flex-row lg:items-center justify-between gap-4")
    ], className="bg-slate-900 border-b border-gray-800 p-6 shadow-2xl"),

    # o main
    html.Div([

        html.Div([
            html.Div([
                html.Div([
                    dcc.Graph(id='mapa-brasil-2', style={'height': '75vh'})
                ], className="lg:w-1/2 w-full p-2"),
                html.Div([
                    dcc.Graph(id='grafico-barras', style={'height': '75vh'})
                ], className="lg:w-1/2 w-full p-2")
            ], className="flex flex-wrap bg-slate-900 rounded-2xl border border-gray-800 shadow-2xl overflow-hidden")
        ], className="px-6 mb-8"),

        # Seção do Filtro (Slider)
        html.Div([
            html.Div([
                html.Label("Linha do Tempo:", className="text-gray-300 font-medium mb-4 block"),
                dcc.Slider(
                    id='ano-slider',
                    min=min(anos_disponiveis_inicial),
                    max=max(anos_disponiveis_inicial),
                    value=ano_max_inicial,
                    marks={str(ano): {
                        "label": str(ano), 
                        "style": {"color": "#9ca3af" if ano % 5 == 0 or ano == ano_max_inicial else "transparent"}
                    } for ano in anos_disponiveis_inicial},
                    step=1,
                    tooltip={"placement": "bottom", "always_visible": True}
                ),
            ], className="bg-gray-800 p-6 rounded-xl border border-gray-700 shadow-lg")
        ], className="px-6"),

        # ── Seção de Ranking ──
        html.Div([
            html.Div([
                html.H2("Ranking de Estados", className="text-2xl font-bold text-gray-100 tracking-tight"),
                html.P("Classificacao, crescimento e evolucao historica", className="text-gray-400 text-sm mt-1")
            ], className="mb-6"),

            html.Div([
                html.Div([
                    dcc.Graph(id='ranking-top-n', style={'height': '50vh'})
                ], className="lg:w-1/2 w-full p-2"),
                html.Div([
                    dcc.Graph(id='ranking-variacao', style={'height': '50vh'})
                ], className="lg:w-1/2 w-full p-2")
            ], className="flex flex-wrap bg-slate-900 rounded-2xl border border-gray-800 shadow-2xl overflow-hidden mb-6"),

            html.Div([
                html.Div([
                    dcc.Graph(id='ranking-evolucao', style={'height': '50vh'})
                ], className="w-full p-2")
            ], className="bg-slate-900 rounded-2xl border border-gray-800 shadow-2xl overflow-hidden")
        ], className="px-6 mt-8"),
        
    ], className="container mx-auto max-w-7xl pt-4 pb-12")
    
], className="bg-slate-950 min-h-screen font-sans text-gray-200")

# ===============  LOGICA DE UPDATE (CALLBACKS) ===============

def get_map_figure(df_csv, ano_selecionado, label_fonte, clicked_uf=None):
    df_filtrado = df_csv[df_csv["período"] == ano_selecionado].copy()
    df_mapa = pd.merge(df_geo_central, df_filtrado, left_on="SIGLA_UF", right_on="nome", how="left")
    df_mapa["valor"] = df_mapa["valor"].fillna(0)
    
    max_valor = df_csv["valor"].max()
    is_projection = " (Projeção)" if (ano_selecionado == 2024 and "homicidios_totais" in label_fonte.lower()) else ""

    fig = px.choropleth_mapbox(
        df_mapa,
        geojson=geojson,
        locations="SIGLA_UF",                
        featureidkey="properties.SIGLA_UF",  
        color="valor",                       
        range_color=(0, max_valor),
        hover_name="NM_UF",                  
        hover_data={"SIGLA_UF": False, "nome": False, "período": False, "valor": True, "CD_UF": False, "AREA_KM2": False},
        color_continuous_scale=BLUE_COLORSCALE,       
        mapbox_style="carto-darkmatter",
        zoom=3.1,
        center={"lat": -16.5, "lon": -53.0}, 
        opacity=0.7,
        labels={"valor": label_fonte},
        template="plotly_dark"
    )
    
    fig.update_layout(
        margin={"r":0,"t":50,"l":0,"b":0}, 
        clickmode='event+select',
        title={
            'text': f"{label_fonte} em {ano_selecionado}{is_projection}",
            'y':0.95, 'x':0.5, 'xanchor': 'center', 'yanchor': 'top',
            'font': {'size': 20, 'color': '#f8fafc'}
        },
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        coloraxis_colorbar=dict(
            title="Quantidade",
            thicknessmode="pixels", thickness=15,
            lenmode="fraction", len=0.6,
            yanchor="middle", y=0.5,
            ticks="outside"
        )
    )

    # Detalhe de Destaque (Highlight) no Mapa
    if clicked_uf:
        df_highlight = df_mapa[df_mapa["SIGLA_UF"] == clicked_uf]
        if not df_highlight.empty:
            fig.add_trace(go.Choroplethmapbox(
                geojson=geojson,
                locations=df_highlight["SIGLA_UF"],
                z=[1], # Valor fictício apenas para preenchimento
                featureidkey="properties.SIGLA_UF",
                colorscale=[[0, 'rgba(255,255,255,0)'], [1, 'rgba(255,255,255,0.3)']], # Overlay leve
                showscale=False,
                marker=dict(line=dict(width=3, color='white'), opacity=0.8), # Borda branca de destaque
                hoverinfo='skip'
            ))

    return fig, df_mapa

# Callback para as interações do painel principal
@app.callback(
    [Output('mapa-brasil-2', 'figure'),
     Output('grafico-barras', 'figure'),
     Output('ano-slider', 'min'),
     Output('ano-slider', 'max'),
     Output('ano-slider', 'marks'),
     Output('ano-slider', 'value'),
     Output('ano-dropdown', 'options'),
     Output('ano-dropdown', 'value')],
    [Input('fonte-dropdown', 'value'),
     Input('ano-slider', 'value'),
     Input('ano-dropdown', 'value'),
     Input('mapa-brasil-2', 'clickData'),
     Input('grafico-barras', 'clickData')]
)
def update_interactive_interface(fonte_csv, slider_ano, dropdown_ano, click_mapa, click_grafico):
    from dash import callback_context
    ctx = callback_context

    # Carregar dados da fonte selecionada
    df_csv = load_dataset_data(fonte_csv)
    anos_disponiveis = sorted(df_csv["período"].unique())
    ano_min = min(anos_disponiveis)
    ano_max = max(anos_disponiveis)
    
    # Identificar qual entrada disparou o callback
    triggered_id = ctx.triggered[0]['prop_id'].split('.')[0] if ctx.triggered else 'fonte-dropdown'
    
    if triggered_id == 'fonte-dropdown':
        ano_selecionado = ano_max
    elif triggered_id == 'ano-slider':
        ano_selecionado = slider_ano
    elif triggered_id == 'ano-dropdown':
        ano_selecionado = dropdown_ano
    else:
        ano_selecionado = dropdown_ano if dropdown_ano else ano_max

    # Garantir que o ano selecionado está dentro dos limites da nova fonte
    ano_selecionado = max(ano_min, min(ano_max, ano_selecionado))

    label_fonte = fonte_csv.replace('_', ' ').replace('-', ' ').title()
    is_projection = " (Projeção)" if (ano_selecionado == 2024 and "homicidios_totais" in fonte_csv) else ""

    # 1. Lógica de seleção de UF (Detectar clique ANTES de gerar o mapa)
    clicked_uf = None
    if triggered_id == 'mapa-brasil-2' and click_mapa:
        clicked_uf = click_mapa['points'][0].get('location')
    elif triggered_id == 'grafico-barras' and click_grafico:
        clicked_uf = click_grafico['points'][0].get('x')

    # 2. Gerar Gráficos com Destaque
    fig_mapa, df_mapa = get_map_figure(df_csv, ano_selecionado, label_fonte, clicked_uf)
    df_barras = df_mapa.sort_values('valor', ascending=False).copy()
    
    if clicked_uf:
        df_barras['cor'] = df_barras['SIGLA_UF'].apply(lambda x: 'Selecionado' if x == clicked_uf else 'Outro')
        fig_bar = px.bar(
            df_barras, x='SIGLA_UF', y='valor', color='cor',
            color_discrete_map={'Selecionado': HIGHLIGHT_BLUE, 'Outro': '#334155'},
            labels={'SIGLA_UF': 'UF', 'valor': 'Total'}, template="plotly_dark",
            title=f"{label_fonte} em {ano_selecionado} (Destaque: {clicked_uf}){is_projection}"
        )
    else:
        fig_bar = px.bar(
            df_barras, x='SIGLA_UF', y='valor',
            labels={'SIGLA_UF': 'UF', 'valor': 'Total'}, template="plotly_dark",
            title=f"Distribuição por Estado em {ano_selecionado}{is_projection}"
        )
        fig_bar.update_traces(marker_color=DEFAULT_BLUE)

    fig_bar.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        margin={"r":20,"t":60,"l":20,"b":40}, xaxis_tickangle=-45,
        clickmode='event+select', title_font={'size': 18, 'color': '#f1f5f9'}
    )

    # 3. Atualizar componentes sincronizados
    marks = {str(ano): {"label": str(ano), "style": {"color": "#9ca3af" if ano % 5 == 0 or ano == ano_max else "transparent"}} for ano in anos_disponiveis}
    dropdown_options = [{'label': f"{ano}{' (Projeção)' if (ano == 2024 and 'homicidios_totais' in fonte_csv) else ''}", 'value': ano} for ano in anos_disponiveis]

    return fig_mapa, fig_bar, ano_min, ano_max, marks, ano_selecionado, dropdown_options, ano_selecionado


# =============== RANKING CALLBACKS ===============

CORES_RANKING = BLUE_COLORSCALE[::-1] # Usar a escala de azul invertida para o ranking (mais escuro primeiro)

@app.callback(
    [Output('ranking-top-n', 'figure'),
     Output('ranking-variacao', 'figure'),
     Output('ranking-evolucao', 'figure')],
    [Input('fonte-dropdown', 'value'),
     Input('ano-dropdown', 'value')]
)
def update_ranking(fonte_csv, ano_selecionado):
    df_csv = load_dataset_data(fonte_csv)
    label_fonte = fonte_csv.replace('_', ' ').replace('-', ' ').title()
    anos = sorted(df_csv["periodo"].unique()) if "periodo" in df_csv.columns else sorted(df_csv["per\u00edodo"].unique())
    col_periodo = "periodo" if "periodo" in df_csv.columns else "per\u00edodo"
    
    if ano_selecionado is None:
        ano_selecionado = max(anos)
    ano_selecionado = max(min(anos), min(max(anos), ano_selecionado))

    # ── TOP 10 ──
    df_ano = df_csv[df_csv[col_periodo] == ano_selecionado].copy()
    df_top = df_ano.sort_values("valor", ascending=True).tail(10)
    
    fig_top = go.Figure(go.Bar(
        x=df_top["valor"],
        y=df_top["nome"],
        orientation='h',
        marker=dict(color=CORES_RANKING[:len(df_top)][::-1]),
        text=[f"{int(v):,}" for v in df_top["valor"]],
        textposition='outside',
        textfont=dict(color='#f1f5f9', size=11)
    ))
    fig_top.update_layout(
        title=dict(text=f"Top 10 - {label_fonte} ({ano_selecionado})", font=dict(size=16, color='#f1f5f9')),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=True, gridcolor='#334155', color='#94a3b8'),
        yaxis=dict(color='#e2e8f0', tickfont=dict(size=12)),
        margin=dict(l=50, r=80, t=50, b=30),
        template='plotly_dark'
    )

    # ── CRESCIMENTO / QUEDA (ultimos 10 anos) ──
    janela = min(10, len(anos))
    ano_inicio = anos[-janela]
    ano_fim = anos[-1]
    df_ini = df_csv[df_csv[col_periodo] == ano_inicio][["nome", "valor"]].rename(columns={"valor": "v_ini"})
    df_end = df_csv[df_csv[col_periodo] == ano_fim][["nome", "valor"]].rename(columns={"valor": "v_fim"})
    df_var = pd.merge(df_ini, df_end, on="nome")
    df_var["pct"] = ((df_var["v_fim"] - df_var["v_ini"]) / df_var["v_ini"].replace(0, 1) * 100).round(1)
    
    # Top 5 crescimento + Top 5 queda
    top_cresc = df_var.nlargest(5, "pct")
    top_queda = df_var.nsmallest(5, "pct")
    df_plot = pd.concat([top_cresc, top_queda]).drop_duplicates("nome")
    df_plot = df_plot.sort_values("pct", ascending=True)
    
    cores_var = ['#22c55e' if p < 0 else HIGHLIGHT_BLUE for p in df_plot["pct"]]
    
    fig_var = go.Figure(go.Bar(
        x=df_plot["pct"],
        y=df_plot["nome"],
        orientation='h',
        marker=dict(color=cores_var),
        text=[f"{v:+.1f}%" for v in df_plot["pct"]],
        textposition='outside',
        textfont=dict(color='#f1f5f9', size=11)
    ))
    fig_var.update_layout(
        title=dict(text=f"Variacao % ({int(ano_inicio)} - {int(ano_fim)})", font=dict(size=16, color='#f1f5f9')),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=True, gridcolor='#334155', color='#94a3b8', zeroline=True, zerolinecolor='#475569'),
        yaxis=dict(color='#e2e8f0', tickfont=dict(size=12)),
        margin=dict(l=50, r=80, t=50, b=30),
        template='plotly_dark'
    )

    # ── EVOLUCAO TOP 5 ──
    top5_nomes = df_ano.nlargest(5, "valor")["nome"].tolist()
    fig_evo = go.Figure()
    for i, uf in enumerate(top5_nomes):
        d = df_csv[df_csv["nome"] == uf].sort_values(col_periodo)
        fig_evo.add_trace(go.Scatter(
            x=d[col_periodo], y=d["valor"], mode='lines+markers',
            name=uf, line=dict(color=CORES_RANKING[i], width=2.5),
            marker=dict(size=4)
        ))
    fig_evo.update_layout(
        title=dict(text=f"Evolucao Historica - Top 5 ({label_fonte})", font=dict(size=16, color='#f1f5f9')),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=False, color='#94a3b8'),
        yaxis=dict(showgrid=True, gridcolor='#334155', color='#94a3b8'),
        legend=dict(font=dict(color='#e2e8f0', size=12)),
        margin=dict(l=50, r=30, t=50, b=30),
        template='plotly_dark'
    )

    return fig_top, fig_var, fig_evo

if __name__ == '__main__':
    app.run(debug=True, port=8050)
