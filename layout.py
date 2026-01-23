import dash_leaflet as dl
from dash import html, dcc
import dash_bootstrap_components as dbc


def _section_header(text: str):
    """Render a thin heading with a rule, matching provided mock."""
    return html.Div(
        [
            html.Span(text, style={'fontSize': '11px', 'color': '#8a8a8a'}),
            html.Div(style={'flex': 1, 'height': '1px', 'backgroundColor': '#e6e6e6', 'marginLeft': '8px'})
        ],
        style={'display': 'flex', 'alignItems': 'center', 'gap': '4px', 'marginBottom': '8px'}
    )

def create_layout():
    """Create the main application layout"""
    
    # Sidebar
    sidebar = html.Div(
        [
            # Header with Logo
            html.Div(
                [
                    html.Img(
                        src='/assets/logo.png',
                        style={'height': '28px', 'marginRight': '10px', 'verticalAlign': 'middle'}
                    ),
                    html.H4(
                        "Bobby's Fantabulous Map Editor",
                        style={
                            'color': '#0d3270',
                            'fontWeight': 'bold',
                            'margin': '0',
                            'display': 'inline-block',
                            'verticalAlign': 'middle',
                            'fontSize': '15px'
                        }
                    ),
                    html.Span("v2.1", style={'fontSize': '11px', 'color': '#666', 'position': 'absolute', 'right': '14px', 'top': '12px'})
                ],
                style={'padding': '14px', 'borderBottom': '1px solid #e6e6e6', 'position': 'relative', 'display': 'flex', 'alignItems': 'center'}
            ),

            # Data Sources Section
            html.Div(
                [
                    _section_header("Data Sources"),
                    dcc.Upload(
                        id='upload-lines',
                        children=html.Button(
                            [html.I(className="fas fa-cloud-upload-alt", style={'marginRight': '6px'}), "Upload Lines"],
                            className='btn-upload',
                            style={'width': '100%', 'marginBottom': '8px', 'padding': '10px', 'backgroundColor': 'white',
                                   'border': '1px solid #1b3c73', 'color': '#1b3c73', 'borderRadius': '4px', 'cursor': 'pointer', 'fontSize': '13px'}
                        ),
                        multiple=False
                    ),
                    dcc.Upload(
                        id='upload-substations',
                        children=html.Button(
                            [html.I(className="fas fa-cloud-upload-alt", style={'marginRight': '6px'}), "Upload Substations"],
                            className='btn-upload',
                            style={'width': '100%', 'padding': '10px', 'backgroundColor': 'white',
                                   'border': '1px solid #f58020', 'color': '#f58020', 'borderRadius': '4px', 'cursor': 'pointer', 'fontSize': '13px'}
                        ),
                        multiple=False
                    ),
                ],
                style={'padding': '14px 16px', 'borderBottom': '1px solid #e6e6e6'}
            ),

            # Map Tools Section
            html.Div(
                [
                    _section_header("Map Tools"),
                    dcc.Tabs(
                        id='map-tools-tabs',
                        value='modify',
                        children=[
                            dcc.Tab(label='Modify geometries', value='modify', className='custom-tab'),
                            dcc.Tab(label='Transform geome', value='transform', className='custom-tab'),
                        ],
                        className='custom-tabs'
                    ),
                ],
                style={'padding': '14px 16px', 'borderBottom': '1px solid #e6e6e6'}
            ),

            # Editor Mode Section
            html.Div(
                [
                    _section_header("Editor Mode"),
                    html.Div(
                        [
                            html.I(className="fas fa-dot-circle", style={'position': 'absolute', 'left': '10px', 'top': '50%', 'transform': 'translateY(-50%)', 'color': '#1b3c73', 'fontSize': '12px'}),
                            dcc.Dropdown(
                                id='editor-mode-dropdown',
                                options=[
                                    {'label': 'View & Edit Features', 'value': 'view'},
                                    {'label': 'Draw Transmission Lines', 'value': 'draw_lines'},
                                    {'label': 'Draw Substations', 'value': 'draw_subs'},
                                    {'label': 'Cut-In Tool (Split Lines)', 'value': 'cut'},
                                ],
                                value='view',
                                clearable=False,
                                style={'marginBottom': '8px', 'paddingLeft': '24px'},
                                optionHeight=32
                            ),
                        ],
                        style={'position': 'relative'}
                    ),
                ],
                style={'padding': '14px 16px', 'borderBottom': '1px solid #e6e6e6'}
            ),

            # Filters Section
            html.Div(
                [
                    _section_header("Filters"),
                    html.Label("Voltage (kV)", style={'fontSize': '12px', 'fontWeight': 'bold', 'marginBottom': '8px', 'display': 'block', 'color': '#1b3c73'}),
                    dcc.Dropdown(
                        id='voltage-dropdown',
                        multi=True,
                        placeholder='Select voltages',
                        options=[{'label': f"{v} kV", 'value': v} for v in [132, 220, 275, 330, 400, 500]],
                        value=[400, 500],
                        style={'marginBottom': '8px'}
                    ),
                    html.Div(
                        [
                            dcc.Input(id='voltage-input', type='number', placeholder='Add kV', min=1, step=1, style={'width': '60%', 'marginRight': '8px', 'height': '32px'}),
                            html.Button('Add', id='voltage-add-btn', n_clicks=0, className='btn btn-primary', style={'width': '35%', 'height': '32px', 'padding': '0 6px'})
                        ],
                        style={'display': 'flex', 'alignItems': 'center'}
                    )
                ],
                style={'padding': '14px 16px', 'borderBottom': '1px solid #e6e6e6'}
            ),

            # Actions Section
            html.Div(
                [
                    _section_header("Actions"),
                    html.Button(
                        "Export Lines",
                        id='export-lines-btn',
                        style={'width': '48%', 'marginRight': '4%', 'padding': '10px', 'backgroundColor': '#0b2d66', 'color': 'white', 'border': 'none', 'borderRadius': '4px', 'fontSize': '13px'}
                    ),
                    html.Button(
                        "Export Subs",
                        id='export-subs-btn',
                        style={'width': '48%', 'padding': '10px', 'backgroundColor': '#f58020', 'color': 'white', 'border': 'none', 'borderRadius': '4px', 'fontSize': '13px'}
                    ),
                ],
                style={'padding': '14px 16px', 'borderBottom': '1px solid #e6e6e6'}
            ),

            # Debug Section
            html.Div(
                [
                    html.Label("Debug", style={'fontSize': '11px', 'color': '#8a8a8a'}),
                    html.Div(
                        [
                            "Selected feature id: None",
                            html.Br(),
                            "Feature geometry: None found"
                        ],
                        id='debug-output',
                        style={'fontSize': '11px', 'color': '#3c3c3c', 'marginTop': '10px', 'minHeight': '32px'}
                    )
                ],
                style={'padding': '14px 16px'}
            ),

            # Download components (hidden)
            dcc.Download(id='download-lines'),
            dcc.Download(id='download-subs'),

            # Store components for data
            dcc.Store(id='lines-data'),
            dcc.Store(id='substations-data'),
            dcc.Store(id='voltage-options', data=[132, 220, 275, 330, 400, 500]),
            dcc.Store(id='selected-feature'),
        ],
        style={
            'width': '235px',
            'backgroundColor': '#ffffff',
            'height': '100vh',
            'overflowY': 'auto',
            'position': 'fixed',
            'left': '0',
            'top': '0',
            'boxShadow': '2px 0 5px rgba(0,0,0,0.08)'
        }
    )
    
    # Main Map Area
    map_area = html.Div(
        [
            dl.Map(
                id='main-map',
                center=[-25, 135],  # Center on Australia
                zoom=5,
                children=[
                    dl.TileLayer(),
                    dl.LayerGroup(id='lines-layer'),
                    dl.LayerGroup(id='substations-layer'),
                    dl.FeatureGroup([
                        dl.EditControl(
                            id='edit-control',
                            draw={
                                'polyline': True,
                                'polygon': True,
                                'circle': False,
                                'circlemarker': False,
                                'marker': True,
                                'rectangle': True,
                            },
                            edit=True,
                            position='topright'
                        ),
                        dl.GeoJSON(id='edit-selection', data=None)
                    ]),
                    dl.ScaleControl(position='bottomleft'),
                    dl.LayersControl(
                        [
                            dl.BaseLayer(
                                dl.TileLayer(url='https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png'),
                                name='OpenStreetMap',
                                checked=True
                            ),
                            dl.BaseLayer(
                                dl.TileLayer(url='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}'),
                                name='Satellite',
                                checked=False
                            ),
                        ],
                        position='topright'
                    ),
                ],
                style={'width': '100%', 'height': '100vh'}
            ),
            
            # Leaflet attribution
            html.Div(
                "Leaflet",
                style={
                    'position': 'absolute',
                    'bottom': '10px',
                    'right': '10px',
                    'backgroundColor': 'rgba(255, 255, 255, 0.8)',
                    'padding': '2px 5px',
                    'fontSize': '11px',
                    'borderRadius': '3px'
                }
            )
        ],
        style={
            'marginLeft': '235px',
            'width': 'calc(100% - 235px)',
            'height': '100vh',
            'position': 'relative'
        }
    )
    
    # Complete Layout
    layout = html.Div(
        [sidebar, map_area],
        style={'margin': '0', 'padding': '0', 'fontFamily': 'Arial, sans-serif'}
    )
    
    return layout
