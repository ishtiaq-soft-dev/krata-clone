import json
import base64
import io
import pandas as pd
import dash_leaflet as dl
from dash import html

def parse_uploaded_file(contents, filename):
    """Parse uploaded file and return data"""
    content_type, content_string = contents.split(',')
    decoded = base64.b64decode(content_string)
    
    try:
        if filename.endswith('.geojson') or filename.endswith('.json'):
            # GeoJSON file
            data = json.loads(decoded.decode('utf-8'))
            return data
        elif filename.endswith('.csv'):
            # CSV file
            df = pd.read_csv(io.StringIO(decoded.decode('utf-8')))
            return df
        elif filename.endswith('.xlsx') or filename.endswith('.xls'):
            # Excel file
            df = pd.read_excel(io.BytesIO(decoded))
            return df
        else:
            raise ValueError(f"Unsupported file type: {filename}")
    except Exception as e:
        raise ValueError(f"Error parsing file: {str(e)}")


def process_lines_data(data):
    """Process lines data and return GeoJSON format"""
    if isinstance(data, dict) and data.get('type') == 'FeatureCollection':
        # Already in GeoJSON format
        return data
    elif isinstance(data, pd.DataFrame):
        # Convert DataFrame to GeoJSON
        # Assume columns: id, name, voltage, geometry (WKT or coordinates)
        features = []
        for idx, row in data.iterrows():
            feature = {
                'type': 'Feature',
                'properties': {
                    'id': row.get('id', idx),
                    'name': row.get('name', f'Line {idx}'),
                    'voltage': row.get('voltage', 'Unknown'),
                },
                'geometry': parse_geometry(row)
            }
            features.append(feature)
        
        return {
            'type': 'FeatureCollection',
            'features': features
        }
    else:
        raise ValueError("Unsupported data format for lines")


def process_substations_data(data):
    """Process substations data and return GeoJSON format"""
    if isinstance(data, dict) and data.get('type') == 'FeatureCollection':
        # Already in GeoJSON format
        return data
    elif isinstance(data, pd.DataFrame):
        # Convert DataFrame to GeoJSON
        # Assume columns: id, name, voltage, lat, lon
        features = []
        for idx, row in data.iterrows():
            feature = {
                'type': 'Feature',
                'properties': {
                    'id': row.get('id', idx),
                    'name': row.get('name', f'Substation {idx}'),
                    'voltage': row.get('voltage', 'Unknown'),
                },
                'geometry': {
                    'type': 'Point',
                    'coordinates': [
                        float(row.get('lon', row.get('longitude', 0))),
                        float(row.get('lat', row.get('latitude', 0)))
                    ]
                }
            }
            features.append(feature)
        
        return {
            'type': 'FeatureCollection',
            'features': features
        }
    else:
        raise ValueError("Unsupported data format for substations")


def parse_geometry(row):
    """Parse geometry from row data"""
    # Try to parse WKT or coordinate columns
    if 'geometry' in row:
        # Assume WKT format or already parsed geometry
        geom = row['geometry']
        if isinstance(geom, str):
            # Simple WKT parsing (simplified)
            if geom.startswith('LINESTRING'):
                coords = parse_wkt_linestring(geom)
                return {'type': 'LineString', 'coordinates': coords}
            elif geom.startswith('POINT'):
                coords = parse_wkt_point(geom)
                return {'type': 'Point', 'coordinates': coords}
        return geom
    elif 'lat' in row and 'lon' in row:
        return {
            'type': 'Point',
            'coordinates': [float(row['lon']), float(row['lat'])]
        }
    else:
        # Default to a point at origin
        return {'type': 'Point', 'coordinates': [0, 0]}


def parse_wkt_linestring(wkt):
    """Parse WKT LINESTRING to coordinates"""
    # Extract coordinates from "LINESTRING (x1 y1, x2 y2, ...)"
    coords_str = wkt.replace('LINESTRING', '').replace('(', '').replace(')', '').strip()
    pairs = coords_str.split(',')
    coordinates = []
    for pair in pairs:
        x, y = pair.strip().split()
        coordinates.append([float(x), float(y)])
    return coordinates


def parse_wkt_point(wkt):
    """Parse WKT POINT to coordinates"""
    # Extract coordinates from "POINT (x y)"
    coords_str = wkt.replace('POINT', '').replace('(', '').replace(')', '').strip()
    x, y = coords_str.split()
    return [float(x), float(y)]


def create_geojson_layer(data, layer_type='lines'):
    """Create a Dash Leaflet GeoJSON layer from data"""
    if not data or 'features' not in data:
        return []
    
    # Style based on layer type
    if layer_type == 'lines':
        style = {
            'color': '#4285F4',
            'weight': 3,
            'opacity': 0.8
        }
    else:  # substations
        style = {
            'color': '#FF6B35',
            'fillColor': '#FF6B35',
            'fillOpacity': 0.8,
            'radius': 8
        }
    
    # Create popup content function
    def create_popup(feature):
        props = feature.get('properties', {})
        popup_content = html.Div([
            html.H6(props.get('name', 'Unknown'), style={'margin': '0 0 5px 0'}),
            html.P([
                html.Strong('Voltage: '),
                html.Span(str(props.get('voltage', 'N/A')))
            ], style={'margin': '0'}),
        ])
        return popup_content
    
    # Create GeoJSON component
    geojson = dl.GeoJSON(
        data=data,
        style=style if layer_type == 'lines' else None,
        pointToLayer=None if layer_type == 'lines' else dl.CircleMarker(radius=8),
        id=f'{layer_type}-geojson',
        zoomToBounds=True
    )
    
    return [geojson]


def get_voltage_color(voltage):
    """Get color based on voltage level"""
    voltage_colors = {
        132: '#4CAF50',
        220: '#2196F3',
        275: '#9C27B0',
        330: '#FF9800',
        400: '#F44336',
        500: '#E91E63',
    }
    
    try:
        v = int(voltage)
        return voltage_colors.get(v, '#757575')
    except:
        return '#757575'


def filter_features_by_voltage(data, voltage_filters):
    """Filter features by voltage levels"""
    if not data or not voltage_filters:
        return data
    
    # Normalize filters to string for comparison
    filter_set = set(str(v) for v in voltage_filters)
    filtered_features = []
    for feature in data.get('features', []):
        voltage = feature.get('properties', {}).get('voltage')
        if str(voltage) in filter_set:
            filtered_features.append(feature)
    
    return {
        'type': 'FeatureCollection',
        'features': filtered_features
    }


def create_sample_lines_data():
    """Create sample lines data for testing"""
    return {
        'type': 'FeatureCollection',
        'features': [
            {
                'type': 'Feature',
                'properties': {'name': 'Line 1', 'voltage': 400},
                'geometry': {
                    'type': 'LineString',
                    'coordinates': [
                        [135.0, -25.0],
                        [138.0, -27.0],
                        [140.0, -26.0]
                    ]
                }
            },
            {
                'type': 'Feature',
                'properties': {'name': 'Line 2', 'voltage': 275},
                'geometry': {
                    'type': 'LineString',
                    'coordinates': [
                        [138.0, -27.0],
                        [138.5, -30.0],
                        [139.0, -32.0]
                    ]
                }
            }
        ]
    }


def create_sample_substations_data():
    """Create sample substations data for testing"""
    return {
        'type': 'FeatureCollection',
        'features': [
            {
                'type': 'Feature',
                'properties': {'name': 'Substation A', 'voltage': 400},
                'geometry': {
                    'type': 'Point',
                    'coordinates': [135.0, -25.0]
                }
            },
            {
                'type': 'Feature',
                'properties': {'name': 'Substation B', 'voltage': 275},
                'geometry': {
                    'type': 'Point',
                    'coordinates': [138.0, -27.0]
                }
            }
        ]
    }
