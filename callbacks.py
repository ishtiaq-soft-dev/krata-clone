from dash import Input, Output, State, callback, no_update
import dash_leaflet as dl
import json
from copy import deepcopy
from utils import (
    parse_uploaded_file,
    process_lines_data,
    process_substations_data,
    create_geojson_layer,
    filter_features_by_voltage,
)


def _assign_ids(data, prefix):
    """Ensure every feature has a stable __fid and a name."""
    if not data or 'features' not in data:
        return data
    features = []
    for idx, feat in enumerate(data['features']):
        f = deepcopy(feat)
        props = f.setdefault('properties', {})
        if '__fid' not in props:
            props['__fid'] = f"{prefix}-{idx}"
        if 'name' not in props:
            props['name'] = f"{prefix.title()} {idx}"
        features.append(f)
    return {'type': 'FeatureCollection', 'features': features}


def _update_feature(data, fid, new_feature):
    if not data or 'features' not in data:
        return data
    updated = []
    for feat in data['features']:
        if feat.get('properties', {}).get('__fid') == fid:
            updated_feat = deepcopy(new_feature)
            # preserve fid and other props
            props = updated_feat.setdefault('properties', {})
            props['__fid'] = fid
            updated.append(updated_feat)
        else:
            updated.append(feat)
    return {'type': 'FeatureCollection', 'features': updated}


def _find_feature(data, fid):
    if not data:
        return None
    for feat in data.get('features', []):
        if feat.get('properties', {}).get('__fid') == fid:
            return feat
    return None


def _build_selection(feature):
    return {'type': 'FeatureCollection', 'features': [feature]} if feature else None


# Main callback registration

def register_callbacks(app):
    """Register all callbacks for the application."""

    # Upload lines
    @app.callback(
        [Output('lines-data', 'data', allow_duplicate=True), Output('debug-output', 'children', allow_duplicate=True)],
        Input('upload-lines', 'contents'),
        State('upload-lines', 'filename'),
        prevent_initial_call=True,
    )
    def upload_lines(contents, filename):
        if contents is None:
            return None, "No file uploaded"
        try:
            raw = parse_uploaded_file(contents, filename)
            processed = process_lines_data(raw)
            processed = _assign_ids(processed, 'L')
            return processed, f"✓ Loaded {filename} successfully"
        except Exception as e:
            return None, f"Error loading file: {str(e)}"

    # Upload substations
    @app.callback(
        [Output('substations-data', 'data', allow_duplicate=True), Output('debug-output', 'children', allow_duplicate=True)],
        Input('upload-substations', 'contents'),
        State('upload-substations', 'filename'),
        prevent_initial_call=True,
    )
    def upload_substations(contents, filename):
        if contents is None:
            return None, "No file uploaded"
        try:
            raw = parse_uploaded_file(contents, filename)
            processed = process_substations_data(raw)
            processed = _assign_ids(processed, 'S')
            return processed, f"✓ Loaded {filename} successfully"
        except Exception as e:
            return None, f"Error loading file: {str(e)}"

    # Voltage: add new option
    @app.callback(
        [Output('voltage-options', 'data'), Output('voltage-input', 'value')],
        Input('voltage-add-btn', 'n_clicks'),
        State('voltage-input', 'value'),
        State('voltage-options', 'data'),
        prevent_initial_call=True,
    )
    def add_voltage(n_clicks, new_voltage, options):
        if not n_clicks:
            return no_update, no_update
        if new_voltage is None:
            return no_update, no_update
        try:
            v = int(new_voltage)
        except ValueError:
            return no_update, no_update
        if v not in options:
            options = sorted(options + [v])
        return options, None

    # Voltage: sync dropdown options and values
    @app.callback(
        [Output('voltage-dropdown', 'options'), Output('voltage-dropdown', 'value')],
        Input('voltage-options', 'data'),
        State('voltage-dropdown', 'value'),
    )
    def sync_voltage_dropdown(options, selected_values):
        opts = [{'label': f"{v} kV", 'value': v} for v in options]
        if selected_values is None:
            selected_values = [400, 500] if 400 in options and 500 in options else options[: min(2, len(options))]
        filtered = [v for v in (selected_values or []) if v in options]
        if not filtered and options:
            filtered = options[: min(2, len(options))]
        return opts, filtered

    # Render layers with filtering
    @app.callback(
        [Output('lines-layer', 'children'), Output('substations-layer', 'children')],
        [Input('lines-data', 'data'), Input('substations-data', 'data'), Input('voltage-dropdown', 'value')],
    )
    def update_layers(lines_data, subs_data, selected_voltages):
        volts = selected_voltages or []
        lines_layer = []
        subs_layer = []
        if lines_data:
            filtered = filter_features_by_voltage(lines_data, volts) if volts else lines_data
            lines_layer = create_geojson_layer(filtered, 'lines')
        if subs_data:
            filtered_subs = filter_features_by_voltage(subs_data, volts) if volts else subs_data
            subs_layer = create_geojson_layer(filtered_subs, 'substations')
        return lines_layer, subs_layer

    # Mode -> EditControl draw/edit config
    @app.callback(
        [Output('edit-control', 'draw'), Output('edit-control', 'edit'), Output('edit-control', 'remove')],
        [Input('editor-mode-dropdown', 'value'), Input('map-tools-tabs', 'value'), Input('selected-feature', 'data')],
    )
    def configure_edit_control(mode, tool_tab, selected_feature):
        draw_cfg = {
            'polyline': False,
            'polygon': False,
            'circle': False,
            'circlemarker': False,
            'marker': False,
            'rectangle': False,
        }
        edit_enabled = False
        remove_enabled = False

        if mode == 'draw_lines':
            draw_cfg['polyline'] = True
        elif mode == 'draw_subs':
            draw_cfg['marker'] = True
        else:
            # view / cut / modify / transform
            edit_enabled = bool(selected_feature) and tool_tab in ['modify', 'transform']
            remove_enabled = False

        # Cut-in tool allows marker drop; keep marker True for cut
        if mode == 'cut':
            draw_cfg['marker'] = True

        return draw_cfg, edit_enabled, remove_enabled

    # Handle feature clicks for modify/transform
    @app.callback(
        [Output('selected-feature', 'data'), Output('edit-selection', 'data'), Output('debug-output', 'children', allow_duplicate=True)],
        [Input('lines-geojson', 'click_feature'), Input('substations-geojson', 'click_feature')],
        [State('map-tools-tabs', 'value'), State('lines-data', 'data'), State('substations-data', 'data')],
        prevent_initial_call=True,
    )
    def select_feature(line_click, sub_click, tool_tab, lines_data, subs_data):
        if tool_tab not in ['modify', 'transform']:
            return no_update, no_update, no_update
        feature = None
        layer_type = None
        if line_click:
            feature = line_click
            layer_type = 'lines'
        if sub_click:
            feature = sub_click
            layer_type = 'substations'
        if not feature:
            return no_update, no_update, no_update
        fid = feature.get('properties', {}).get('__fid')
        selection = {'layer': layer_type, 'fid': fid}
        return selection, _build_selection(feature), f"Selected feature id: {fid or 'None'}"

    # Apply edits coming from EditControl
    @app.callback(
        [
            Output('lines-data', 'data', allow_duplicate=True),
            Output('substations-data', 'data', allow_duplicate=True),
            Output('debug-output', 'children', allow_duplicate=True),
        ],
        Input('edit-control', 'geojson'),
        [State('selected-feature', 'data'), State('map-tools-tabs', 'value'), State('lines-data', 'data'), State('substations-data', 'data')],
        prevent_initial_call=True,
    )
    def save_edits(geojson_data, selected_feature, tool_tab, lines_data, subs_data):
        if not geojson_data:
            return no_update, no_update, no_update
        if not selected_feature:
            return no_update, no_update, no_update
        fid = selected_feature.get('fid')
        layer = selected_feature.get('layer')
        features = geojson_data.get('features', [])
        if not features:
            return no_update, no_update, no_update
        edited = features[0]
        if layer == 'lines':
            updated = _update_feature(lines_data, fid, edited)
            return updated, no_update, "Saved edits"
        if layer == 'substations':
            updated = _update_feature(subs_data, fid, edited)
            return no_update, updated, "Saved edits"
        return no_update, no_update, no_update

    # Clear selection when switching tools
    @app.callback(
        [
            Output('selected-feature', 'data', allow_duplicate=True),
            Output('edit-selection', 'data', allow_duplicate=True),
        ],
        Input('map-tools-tabs', 'value'),
        prevent_initial_call=True,
    )
    def clear_selection_on_tab(tab_value):
        if tab_value in ['modify', 'transform']:
            return no_update, no_update
        return None, None
