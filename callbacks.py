from dash import Input, Output, State, callback, no_update, html, ALL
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
        [Output('lines-data', 'data'), Output('debug-output', 'children', allow_duplicate=True)],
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
        [Output('substations-data', 'data'), Output('debug-output', 'children', allow_duplicate=True)],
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

    # Map Tools: Handle button clicks
    @app.callback(
        [Output('map-tools-tabs', 'data'),
         Output('map-tool-modify', 'style'),
         Output('map-tool-transform', 'style')],
        [Input('map-tool-modify', 'n_clicks'),
         Input('map-tool-transform', 'n_clicks')],
        prevent_initial_call=True,
    )
    def update_map_tools(modify_clicks, transform_clicks):
        ctx = callback.triggered[0] if callback.triggered else None
        if not ctx:
            return 'modify', no_update, no_update
        
        button_id = ctx['prop_id'].split('.')[0]
        if button_id == 'map-tool-modify':
            active_style = {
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
            inactive_style = {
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
            return 'modify', active_style, inactive_style
        else:
            active_style = {
                'flex': '1',
                'padding': '8px 12px',
                'backgroundColor': '#e6e6e6',
                'color': '#3c3c3c',
                'border': 'none',
                'borderRadius': '0 4px 4px 0',
                'cursor': 'pointer',
                'fontSize': '13px',
                'fontWeight': 'normal'
            }
            inactive_style = {
                'flex': '1',
                'padding': '8px 12px',
                'backgroundColor': 'white',
                'color': '#3c3c3c',
                'border': '1px solid #e6e6e6',
                'borderLeft': 'none',
                'borderRadius': '4px 0 0 4px',
                'cursor': 'pointer',
                'fontSize': '13px',
                'fontWeight': 'normal'
            }
            return 'transform', inactive_style, active_style

    # Voltage tags: Remove tag when X is clicked
    @app.callback(
        [Output('voltage-selected', 'data'),
         Output('voltage-tags-container', 'children')],
        Input({'type': 'voltage-tag-close', 'index': ALL}, 'n_clicks'),
        State('voltage-selected', 'data'),
        prevent_initial_call=True,
    )
    def remove_voltage_tag(clicks, selected_voltages):
        ctx = callback.triggered[0] if callback.triggered else None
        if not ctx:
            return no_update, no_update
        
        # Get the index from the triggered component
        triggered_id = ctx['prop_id']
        if isinstance(triggered_id, dict) and 'index' in triggered_id:
            voltage_to_remove = triggered_id['index']
            if voltage_to_remove in (selected_voltages or []):
                new_selected = [v for v in selected_voltages if v != voltage_to_remove]
            else:
                new_selected = selected_voltages or []
        else:
            new_selected = selected_voltages or []
        
        # Rebuild tags
        tags = [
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
            ) for v in new_selected
        ]
        
        return new_selected, tags

    # Render layers with filtering
    @app.callback(
        [Output('lines-layer', 'children'), Output('substations-layer', 'children')],
        [Input('lines-data', 'data'), Input('substations-data', 'data'), Input('voltage-selected', 'data')],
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

    # Editor Mode: Update instruction text and UI dynamically
    @app.callback(
        Output('editor-mode-instruction', 'children'),
        Input('editor-mode-dropdown', 'value'),
    )
    def update_editor_mode_instruction(mode):
        instructions = {
            'draw_lines': html.Span(
                "Click on the map to draw transmission lines.",
                style={'fontSize': '11px', 'color': '#8a8a8a'}
            ),
            'draw_subs': html.Span(
                "Click on the map to place substations.",
                style={'fontSize': '11px', 'color': '#8a8a8a'}
            ),
            'cut': html.Span(
                "Select 'Cut-In Tool' to split lines.",
                style={'fontSize': '11px', 'color': '#8a8a8a'}
            ),
            'view': html.Span(
                "Select features to view and edit properties.",
                style={'fontSize': '11px', 'color': '#8a8a8a'}
            ),
        }
        return instructions.get(mode, html.Span("", style={'fontSize': '11px', 'color': '#8a8a8a'}))

    # Mode -> EditControl draw/edit config
    @app.callback(
        [Output('edit-control', 'draw'), Output('edit-control', 'edit'), Output('edit-control', 'remove')],
        [Input('editor-mode-dropdown', 'value'), Input('map-tools-tabs', 'data'), Input('selected-feature', 'data')],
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
        [State('map-tools-tabs', 'data'), State('lines-data', 'data'), State('substations-data', 'data')],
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
        geom_text = "None found"
        if feature.get('geometry'):
            geom_type = feature.get('geometry', {}).get('type', 'Unknown')
            geom_text = f"{geom_type} geometry"
        return selection, _build_selection(feature), [
            f"Selected feature id: {fid or 'None'}",
            html.Br(),
            f"Feature geometry: {geom_text}"
        ]

    # Apply edits coming from EditControl
    @app.callback(
        [Output('lines-data', 'data', allow_duplicate=True), Output('substations-data', 'data', allow_duplicate=True), Output('debug-output', 'children', allow_duplicate=True)],
        Input('edit-control', 'geojson'),
        [State('selected-feature', 'data'), State('map-tools-tabs', 'data'), State('lines-data', 'data'), State('substations-data', 'data')],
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
            return updated, no_update, [
                f"Selected feature id: {fid or 'None'}",
                html.Br(),
                "Feature geometry: Saved edits"
            ]
        if layer == 'substations':
            updated = _update_feature(subs_data, fid, edited)
            return no_update, updated, [
                f"Selected feature id: {fid or 'None'}",
                html.Br(),
                "Feature geometry: Saved edits"
            ]
        return no_update, no_update, no_update

    # Clear selection when switching tools
    @app.callback(
        [Output('selected-feature', 'data', allow_duplicate=True), Output('edit-selection', 'data', allow_duplicate=True)],
        Input('map-tools-tabs', 'data'),
        prevent_initial_call=True,
    )
    def clear_selection_on_tab(tab_value):
        if tab_value in ['modify', 'transform']:
            return no_update, no_update
        return None, None
