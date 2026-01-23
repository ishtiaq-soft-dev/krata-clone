"""
Bobby's Fantabulous Map Editor - Main Application
A professional GIS mapping tool for editing transmission lines and substations
"""

from dash import Dash
import dash_bootstrap_components as dbc
from layout import create_layout
from callbacks import register_callbacks

# Create the Dash application
app = Dash(
    __name__,
    external_stylesheets=[
        dbc.themes.BOOTSTRAP,
        'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.4/css/all.min.css'
    ],
    suppress_callback_exceptions=True,
    prevent_initial_callbacks=True
)

# Set the layout
app.layout = create_layout()

# Register all callbacks
register_callbacks(app)

if __name__ == "__main__":
    app.run(debug=True, port=8050)
