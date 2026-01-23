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
                    html.Div(
                        [
                            html.Button(
                                "Modify geometries",
                                id='map-tool-modify',
                                n_clicks=0,
                                className='map-tool-btn',
                                style={
                                    'flex': '1',
                                    'padding': '8px 12px',
                                    'backgroundColor': '#e6e6e6',
                                    'color': '#3c3c3c',
                                    'border': 'none',
                                    'borderRadius': '4px 0 0 4px',
                                    'cursor': 'pointer',
                                    'fontSize': '13px',
                                    'fontWeight': 'normal'
                                }
                            ),
                            html.Button(
                                "Transform geome",
                                id='map-tool-transform',
                                n_clicks=0,
                                className='map-tool-btn',
                                style={
                                    'flex': '1',
                                    'padding': '8px 12px',
                                    'backgroundColor': 'white',
                                    'color': '#3c3c3c',
                                    'border': '1px solid #e6e6e6',
                                    'borderLeft': 'none',
                                    'borderRadius': '0 4px 4px 0',
                                    'cursor': 'pointer',
                                    'fontSize': '13px',
                                    'fontWeight': 'normal'
                                }
                            ),
                        ],
                        style={'display': 'flex', 'gap': '0'}
                    ),
                    dcc.Store(id='map-tools-tabs', data='modify'),
                ],
                style={'padding': '14px 16px', 'borderBottom': '1px solid #e6e6e6'}
            ),

            # Editor Mode Section
            html.Div(
                [
                    _section_header("Editor Mode"),
                    html.Div(
                        [
                            html.I(
                                className="fas fa-project-diagram",
                                style={
                                    'position': 'absolute',
                                    'left': '10px',
                                    'top': '50%',
                                    'transform': 'translateY(-50%)',
                                    'color': '#3c3c3c',
                                    'fontSize': '14px',
                                    'zIndex': 1
                                }
                            ),
                            dcc.Dropdown(
                                id='editor-mode-dropdown',
                                options=[
                                    {'label': 'Draw Transmission Lines', 'value': 'draw_lines'},
                                    {'label': 'Draw Substations', 'value': 'draw_subs'},
                                    {'label': 'Cut-In Tool (Split Lines)', 'value': 'cut'},
                                    {'label': 'View & Edit Features', 'value': 'view'},
                                ],
                                value='draw_lines',
                                clearable=False,
                                style={
                                    'marginBottom': '8px',
                                    'paddingLeft': '28px',
                                    'backgroundColor': 'white',
                                    'border': '1px solid #e6e6e6',
                                    'borderRadius': '4px'
                                },
                                optionHeight=32
                            ),
                        ],
                        style={'position': 'relative', 'marginBottom': '8px'}
                    ),
                    html.Div(
                        id='editor-mode-instruction',
                        children=html.Span(
                            "Select 'Cut-In Tool' to split lines.",
                            style={'fontSize': '11px', 'color': '#8a8a8a'}
                        ),
                    ),
                ],
                style={'padding': '14px 16px', 'borderBottom': '1px solid #e6e6e6'}
            ),

            # Filters Section
            html.Div(
                [
                    _section_header("Filters"),
                    html.Label("Voltage (kV)", style={'fontSize': '12px', 'fontWeight': 'bold', 'marginBottom': '8px', 'display': 'block', 'color': '#3c3c3c'}),
                    html.Div(
                        id='voltage-tags-container',
                        children=[
                            html.Span(
                                [
                                    f"{v} kV",
                                    html.Span(
                                        "×",
                                        id={'type': 'voltage-tag-close', 'index': v},
                                        n_clicks=0,
                                        style={
                                            'marginLeft': '6px',
                                            'cursor': 'pointer',
                                            'fontSize': '12px',
                                            'fontWeight': 'bold'
                                        }
                                    )
                                ],
                                className='voltage-tag',
                                style={
                                    'display': 'inline-block',
                                    'padding': '4px 8px',
                                    'margin': '2px 4px 2px 0',
                                    'backgroundColor': '#f5f5f5',
                                    'border': '1px solid #d0d0d0',
                                    'borderRadius': '4px',
                                    'fontSize': '12px',
                                    'color': '#3c3c3c'
                                }
                            ) for v in [132, 220, 275, 330, 400, 500]
                        ],
                        style={
                            'minHeight': '60px',
                            'maxHeight': '120px',
                            'overflowY': 'auto',
                            'padding': '8px',
                            'border': '1px solid #e6e6e6',
                            'borderRadius': '4px',
                            'backgroundColor': 'white',
                            'marginBottom': '8px'
                        }
                    ),
                    dcc.Store(id='voltage-selected', data=[132, 220, 275, 330, 400, 500]),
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
            dcc.Store(id='edit-selection'),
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
                        )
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
