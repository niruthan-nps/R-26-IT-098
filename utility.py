import numpy as np
import pandas as pd
import json
from datetime import datetime
from typing import Dict, List, Any
import warnings

warnings.filterwarnings('ignore')


class NumpyEncoder(json.JSONEncoder):


    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        if isinstance(obj, np.bool_):
            return bool(obj)
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super(NumpyEncoder, self).default(obj)


# Geographic data management for countries and ports/airports

class GeographicData:


    def __init__(self):
        self.country_ports = {
            'China': ['Shanghai', 'Hong Kong'],
            'Singapore': ['Singapore'],
            'Netherlands': ['Rotterdam'],
            'UAE': ['Dubai'],
            'USA': ['Los Angeles', 'Houston'],
            'South Korea': ['Busan'],
            'Belgium': ['Antwerp'],
            'Germany': ['Hamburg'],
            'Japan': ['Tokyo'],
            'Australia': ['Melbourne'],
            'Brazil': ['Santos'],
            'South Africa': ['Durban'],
            'Sri Lanka': ['Colombo']
        }

        self.country_airports = {
            'USA': ['ATL', 'LAX', 'JFK'],
            'China': ['PEK', 'PVG'],
            'UAE': ['DXB'],
            'Japan': ['HND'],
            'UK': ['LHR'],
            'France': ['CDG'],
            'Germany': ['FRA'],
            'Netherlands': ['AMS'],
            'Turkey': ['IST']
        }

        self.country_coords = {
            'China': {'lat': 35.0, 'lon': 105.0},
            'Singapore': {'lat': 1.3521, 'lon': 103.8198},
            'Netherlands': {'lat': 52.1326, 'lon': 5.2913},
            'UAE': {'lat': 23.4241, 'lon': 53.8478},
            'USA': {'lat': 37.0902, 'lon': -95.7129},
            'South Korea': {'lat': 35.9078, 'lon': 127.7669},
            'Belgium': {'lat': 50.5039, 'lon': 4.4699},
            'Germany': {'lat': 51.1657, 'lon': 10.4515},
            'Japan': {'lat': 36.2048, 'lon': 138.2529},
            'Australia': {'lat': -25.2744, 'lon': 133.7751},
            'Brazil': {'lat': -14.2350, 'lon': -51.9253},
            'South Africa': {'lat': -30.5595, 'lon': 22.9375},
            'Sri Lanka': {'lat': 7.8731, 'lon': 80.7718},
            'UK': {'lat': 51.5074, 'lon': -0.1278},
            'France': {'lat': 46.2276, 'lon': 2.2137},
            'Turkey': {'lat': 38.9637, 'lon': 35.2433}
        }

    @staticmethod
    # Calculate distance between two points in km
    def haversine_distance(lat1, lon1, lat2, lon2):

        R = 6371
        lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
        c = 2 * np.arcsin(np.sqrt(a))
        return R * c

    @staticmethod
    # Get current season based on date
    def get_current_season():

        month = datetime.now().month
        if month in [12, 1, 2]:
            return "Winter"
        elif month in [3, 4, 5]:
            return "Spring"
        elif month in [6, 7, 8]:
            return "Summer"
        else:
            return "Fall"