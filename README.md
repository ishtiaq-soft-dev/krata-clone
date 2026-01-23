# Bobby's Fantabulous Map Editor

A professional GIS mapping tool for editing transmission lines and substations with an intuitive interface.

## Features

- **Interactive Map Interface**: Full-featured map with drawing, editing, and selection tools
- **Data Upload**: GeoJSON, CSV, and Excel for lines and substations
- **Line & Substation Management**: Visualize, select, and edit transmission features
- **Voltage Filtering**: Multi-select voltage chips (132-500 kV) with add/remove custom voltages
- **Map Tools**: 
  - Modify geometries (select → edit with Leaflet controls, save back to memory)
  - Transform geometries (select → move/reshape markers/lines; rotation requires plugin if needed)
  - Cut-in tool for splitting lines
- **Exports**: GeoJSON export for lines and substations
- **Multiple Base Layers**: OpenStreetMap and Satellite

## Project Structure

```
Bobby's Fantabulous Map Editor/
│
├── app.py              # Main application entry point
├── layout.py           # UI layout and component definitions
├── callbacks.py        # Dash callback functions
├── utils.py            # Utility functions for data processing
├── test.py             # Unit tests
└── README.md           # This file
```

## Installation

1. Ensure you have Python 3.11+ installed

2. Install required packages:
```bash
pip install dash dash-leaflet dash-extensions dash-bootstrap-components pandas openpyxl
```

## Running the Application

1. Activate your virtual environment (if using one):
```bash
.\.venv\Scripts\Activate.ps1  # Windows PowerShell
```

2. Run the application:
```bash
python app.py
```

3. Open your browser and navigate to:
```
http://127.0.0.1:8050/
```

## Usage

### Uploading Data

1. **Upload Lines**: Click "Upload Lines" to import transmission line data (GeoJSON, CSV, or Excel)
2. **Upload Substations**: Click "Upload Substations" to import substation data

### Editing & Transforming

1) Pick **Map Tools** tab:
  - **Modify geometries**: click a line/substation → it becomes selected and editable; save via Leaflet edit toolbar writes to in-memory GeoJSON.
  - **Transform geome**: click and move features (lines/markers). Leaflet supports moving/reshaping; rotation would need a plugin.

2) Pick **Editor Mode**:
  - **View & Edit Features**: select and edit existing features
  - **Draw Transmission Lines**: draw polylines
  - **Draw Substations**: drop markers
  - **Cut-In Tool (Split Lines)**: drop marker to split

3) Use the Leaflet edit toolbar (top-right) to save/cancel edits.

### Filtering

Use the voltage filters to show/hide features by voltage level. Chips are removable; add custom kV via the input and Add button.

### Exporting Data

Click **Export Lines** or **Export Subs** to download current in-memory GeoJSON (including edits).

## File Format Support

### GeoJSON Format
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "name": "Line 1",
        "voltage": 400
      },
      "geometry": {
        "type": "LineString",
        "coordinates": [[lon1, lat1], [lon2, lat2]]
      }
    }
  ]
}
```

### CSV Format (Lines)
```
id,name,voltage,geometry
1,Line 1,400,"LINESTRING (135.0 -25.0, 138.0 -27.0)"
```

### CSV Format (Substations)
```
id,name,voltage,lat,lon
1,Substation A,400,-25.0,135.0
```

## Testing

Run the test suite:
```bash
python test.py
```

## Technologies Used

- **Dash**: Web application framework
- **Dash Leaflet**: Interactive maps
- **Dash Bootstrap Components**: UI components
- **Pandas**: Data processing
- **Python 3.11**: Core language

## Development

### Adding New Features

1. Add UI components in `layout.py`
2. Implement callback logic in `callbacks.py`
3. Add utility functions in `utils.py`
4. Write tests in `test.py`

### Modifying Styles

Global styles and logo are served from `/assets/custom.css` and `/assets/logo.png`. Update those to change branding.

## Troubleshooting

### Import Errors
If you see import errors, ensure all dependencies are installed:
```bash
pip install --upgrade dash dash-leaflet dash-extensions dash-bootstrap-components pandas openpyxl
```

### Port Already in Use
If port 8050 is already in use, modify the port in `app.py`:
```python
app.run(debug=True, port=8051)  # Use a different port
```

## License

© 2026 Bobby's Fantabulous Map Editor

## Version

v2.1

---

**Note**: This application is designed for professional GIS editing of power transmission infrastructure. Ensure proper data backup before making modifications.
