"""
Test module for Bobby's Fantabulous Map Editor
"""

import unittest
from utils import (
    parse_wkt_linestring, 
    parse_wkt_point, 
    get_voltage_color,
    create_sample_lines_data,
    create_sample_substations_data
)


class TestUtils(unittest.TestCase):
    """Test utility functions"""
    
    def test_parse_wkt_linestring(self):
        """Test WKT LINESTRING parsing"""
        wkt = "LINESTRING (135.0 -25.0, 138.0 -27.0, 140.0 -26.0)"
        coords = parse_wkt_linestring(wkt)
        self.assertEqual(len(coords), 3)
        self.assertEqual(coords[0], [135.0, -25.0])
        self.assertEqual(coords[1], [138.0, -27.0])
        self.assertEqual(coords[2], [140.0, -26.0])
    
    def test_parse_wkt_point(self):
        """Test WKT POINT parsing"""
        wkt = "POINT (135.0 -25.0)"
        coords = parse_wkt_point(wkt)
        self.assertEqual(coords, [135.0, -25.0])
    
    def test_get_voltage_color(self):
        """Test voltage color mapping"""
        self.assertEqual(get_voltage_color(132), '#4CAF50')
        self.assertEqual(get_voltage_color(400), '#F44336')
        self.assertEqual(get_voltage_color(999), '#757575')  # Unknown voltage
    
    def test_create_sample_lines_data(self):
        """Test sample lines data creation"""
        data = create_sample_lines_data()
        self.assertEqual(data['type'], 'FeatureCollection')
        self.assertIsInstance(data['features'], list)
        self.assertGreater(len(data['features']), 0)
        
        # Check first feature
        feature = data['features'][0]
        self.assertEqual(feature['type'], 'Feature')
        self.assertIn('geometry', feature)
        self.assertIn('properties', feature)
        self.assertEqual(feature['geometry']['type'], 'LineString')
    
    def test_create_sample_substations_data(self):
        """Test sample substations data creation"""
        data = create_sample_substations_data()
        self.assertEqual(data['type'], 'FeatureCollection')
        self.assertIsInstance(data['features'], list)
        self.assertGreater(len(data['features']), 0)
        
        # Check first feature
        feature = data['features'][0]
        self.assertEqual(feature['type'], 'Feature')
        self.assertIn('geometry', feature)
        self.assertIn('properties', feature)
        self.assertEqual(feature['geometry']['type'], 'Point')


class TestGeoJSONStructure(unittest.TestCase):
    """Test GeoJSON data structure"""
    
    def test_lines_geojson_structure(self):
        """Test lines GeoJSON has correct structure"""
        data = create_sample_lines_data()
        
        # Validate FeatureCollection
        self.assertIn('type', data)
        self.assertIn('features', data)
        
        # Validate features
        for feature in data['features']:
            self.assertIn('type', feature)
            self.assertIn('geometry', feature)
            self.assertIn('properties', feature)
            
            # Validate geometry
            geometry = feature['geometry']
            self.assertIn('type', geometry)
            self.assertIn('coordinates', geometry)
            
            # LineStrings should have array of coordinate pairs
            if geometry['type'] == 'LineString':
                self.assertIsInstance(geometry['coordinates'], list)
                self.assertGreater(len(geometry['coordinates']), 1)
    
    def test_substations_geojson_structure(self):
        """Test substations GeoJSON has correct structure"""
        data = create_sample_substations_data()
        
        # Validate FeatureCollection
        self.assertIn('type', data)
        self.assertIn('features', data)
        
        # Validate features
        for feature in data['features']:
            self.assertIn('type', feature)
            self.assertIn('geometry', feature)
            self.assertIn('properties', feature)
            
            # Validate geometry
            geometry = feature['geometry']
            self.assertIn('type', geometry)
            self.assertIn('coordinates', geometry)
            
            # Points should have [lon, lat]
            if geometry['type'] == 'Point':
                self.assertIsInstance(geometry['coordinates'], list)
                self.assertEqual(len(geometry['coordinates']), 2)


def run_tests():
    """Run all tests"""
    unittest.main(argv=[''], verbosity=2, exit=False)


if __name__ == '__main__':
    run_tests()
