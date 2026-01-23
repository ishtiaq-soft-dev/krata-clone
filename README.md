# Bobby's Fantabulous Map Editor

A professional GIS mapping tool for editing transmission lines and substations with an intuitive interface.

## Features

- **Interactive Map Interface**: Full-featured map with drawing and editing tools
- **Data Upload**: Support for GeoJSON, CSV, and Excel files
- **Line & Substation Management**: Visualize and edit power transmission infrastructure
- **Voltage Filtering**: Filter features by voltage levels (132-500 kV)
- **Map Tools**: 
  - Modify geometries
  - Transform geometries
  - Cut-in tool for splitting lines
- **Export Functionality**: Export edited data in GeoJSON format
- **Multiple Base Layers**: Switch between OpenStreetMap and Satellite views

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

### Editing Features

1. Select an **Editor Mode**:
   - **Cut-In Tool**: Split existing lines
   - **Draw Tool**: Draw new features
   - **Edit Tool**: Modify existing features
   - **Delete Tool**: Remove features

2. Use the map drawing controls on the right side of the map

### Filtering

Use the voltage filters to show/hide features by voltage level:
- 132 kV
- 220 kV
- 275 kV
- 330 kV
- 400 kV
- 500 kV

### Exporting Data

1. Click **Export Lines** to download all line features as GeoJSON
2. Click **Export Subs** to download all substation features as GeoJSON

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

Custom CSS is included in the `app.index_string` in `app.py`. Modify the style section to change appearance.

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
