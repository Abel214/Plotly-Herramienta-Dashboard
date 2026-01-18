import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, html, dcc, callback, Output, Input

# Cargar datos
df = pd.read_excel('datos_dc_comics_limpio.xlsx')

# CONVERTIR COLUMNAS A TIPO CORRECTO
df['APPEARANCES'] = pd.to_numeric(df['APPEARANCES'], errors='coerce')
df['YEAR'] = pd.to_numeric(df['YEAR'], errors='coerce')

# Rellenar NaN con 0 en APPEARANCES para evitar problemas
df['APPEARANCES'] = df['APPEARANCES'].fillna(0)

# Inicializar la app
app = Dash(__name__)

# Layout del dashboard
app.layout = html.Div([
    html.H1("Dashboard DC Comics", style={'textAlign': 'center', 'color': '#2c3e50', 'marginBottom': '20px'}),
    
    # Filtros
    html.Div([
        html.Label("Filtrar por Alineación:", style={'fontWeight': 'bold', 'fontSize': '16px'}),
        dcc.Dropdown(
            id='align-filter',
            options=[{'label': 'Todos', 'value': 'ALL'}] + 
                    [{'label': i, 'value': i} for i in df['ALIGN'].unique() if i != 'DESCONOCIDO'],
            value='ALL',
            style={'width': '50%', 'marginTop': '10px'}
        ),
    ], style={'padding': '20px', 'backgroundColor': '#f8f9fa', 'borderRadius': '5px', 'marginBottom': '20px'}),
    
    # Gráficos en grid
    html.Div([
        html.Div([
            dcc.Graph(id='pie-align')
        ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
        
        html.Div([
            dcc.Graph(id='bar-sex')
        ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
    ]),
    
    html.Div([
        html.Div([
            dcc.Graph(id='top-characters')
        ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
        
        html.Div([
            dcc.Graph(id='timeline')
        ], style={'width': '48%', 'display': 'inline-block', 'padding': '10px'}),
    ]),
    
    # Tabla de datos
    html.Div([
        html.H3("Estadísticas Generales", style={'textAlign': 'center', 'marginTop': '30px'}),
        html.Div(id='stats-table', style={'padding': '20px'})
    ])
], style={'fontFamily': 'Arial, sans-serif', 'padding': '20px', 'backgroundColor': '#ffffff'})

# Callbacks para interactividad
@callback(
    [Output('pie-align', 'figure'),
     Output('bar-sex', 'figure'),
     Output('top-characters', 'figure'),
     Output('timeline', 'figure'),
     Output('stats-table', 'children')],
    Input('align-filter', 'value')
)
def update_graphs(selected_align):
    # Filtrar datos
    if selected_align == 'ALL':
        filtered_df = df.copy()
    else:
        filtered_df = df[df['ALIGN'] == selected_align].copy()
    
    # 1. Pie Chart - Alineación
    align_counts = filtered_df['ALIGN'].value_counts()
    fig_pie = px.pie(
        values=align_counts.values,
        names=align_counts.index,
        title='<b>Distribución por Alineación</b>',
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    
    # 2. Bar Chart - Sexo
    sex_counts = filtered_df['SEX'].value_counts()
    fig_bar = px.bar(
        x=sex_counts.index,
        y=sex_counts.values,
        title='<b>Distribución por Sexo</b>',
        labels={'x': 'Sexo', 'y': 'Cantidad'},
        color=sex_counts.index,
        color_discrete_sequence=px.colors.qualitative.Pastel
    )
    fig_bar.update_traces(texttemplate='%{y}', textposition='outside')
    fig_bar.update_layout(showlegend=False)
    
    # 3. Top 10 Personajes - CORREGIDO
    # Filtrar solo personajes con apariciones > 0 y convertir a numérico
    valid_appearances = filtered_df[filtered_df['APPEARANCES'] > 0].copy()
    
    if len(valid_appearances) > 0:
        top_10 = valid_appearances.nlargest(10, 'APPEARANCES')[['name', 'APPEARANCES']]
        
        fig_top = px.bar(
            top_10,
            x='APPEARANCES',
            y='name',
            orientation='h',
            title='<b>Top 10 Personajes (Apariciones)</b>',
            labels={'APPEARANCES': 'Apariciones', 'name': 'Personaje'},
            color='APPEARANCES',
            color_continuous_scale='Viridis'
        )
        fig_top.update_layout(yaxis={'categoryorder': 'total ascending'})
    else:
        # Si no hay datos, crear gráfico vacío
        fig_top = go.Figure()
        fig_top.add_annotation(
            text="No hay datos disponibles",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=20)
        )
        fig_top.update_layout(title='<b>Top 10 Personajes (Apariciones)</b>')
    
    # 4. Timeline - CORREGIDO
    year_data = filtered_df[filtered_df['YEAR'].notna()].copy()
    
    if len(year_data) > 0:
        year_counts = year_data['YEAR'].value_counts().sort_index()
        
        fig_timeline = px.line(
            x=year_counts.index,
            y=year_counts.values,
            title='<b>Personajes Introducidos por Año</b>',
            labels={'x': 'Año', 'y': 'Cantidad de Personajes'},
            markers=True
        )
        fig_timeline.update_traces(line_color='#636EFA', marker=dict(size=8))
    else:
        # Si no hay datos, crear gráfico vacío
        fig_timeline = go.Figure()
        fig_timeline.add_annotation(
            text="No hay datos de años disponibles",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=20)
        )
        fig_timeline.update_layout(title='<b>Personajes Introducidos por Año</b>')
    
    # 5. Estadísticas - CORREGIDO
    total = len(filtered_df)
    vivos = len(filtered_df[filtered_df['ALIVE'] == 'Living Characters'])
    promedio_apariciones = filtered_df['APPEARANCES'].mean()
    
    stats = html.Div([
        html.Div([
            html.H2(f"{total:,}", style={'color': '#667eea', 'margin': '0'}),
            html.P("Total Personajes", style={'margin': '5px 0', 'color': '#666'})
        ], style={'display': 'inline-block', 'width': '23%', 'textAlign': 'center', 
                  'padding': '20px', 'backgroundColor': '#f8f9fa', 'borderRadius': '10px', 'margin': '5px'}),
        
        html.Div([
            html.H2(f"{vivos:,}", style={'color': '#4CAF50', 'margin': '0'}),
            html.P("Personajes Vivos", style={'margin': '5px 0', 'color': '#666'})
        ], style={'display': 'inline-block', 'width': '23%', 'textAlign': 'center',
                  'padding': '20px', 'backgroundColor': '#f8f9fa', 'borderRadius': '10px', 'margin': '5px'}),
        
        html.Div([
            html.H2(f"{promedio_apariciones:.1f}", style={'color': '#FF9800', 'margin': '0'}),
            html.P("Promedio Apariciones", style={'margin': '5px 0', 'color': '#666'})
        ], style={'display': 'inline-block', 'width': '23%', 'textAlign': 'center',
                  'padding': '20px', 'backgroundColor': '#f8f9fa', 'borderRadius': '10px', 'margin': '5px'}),
        
        html.Div([
            html.H2(f"{filtered_df['APPEARANCES'].sum():,.0f}", style={'color': '#E91E63', 'margin': '0'}),
            html.P("Total Apariciones", style={'margin': '5px 0', 'color': '#666'})
        ], style={'display': 'inline-block', 'width': '23%', 'textAlign': 'center',
                  'padding': '20px', 'backgroundColor': '#f8f9fa', 'borderRadius': '10px', 'margin': '5px'}),
    ], style={'textAlign': 'center'})
    
    return fig_pie, fig_bar, fig_top, fig_timeline, stats

# Ejecutar la app - CORREGIDO
if __name__ == '__main__':
    app.run(debug=True, port=8050)