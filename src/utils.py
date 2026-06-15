# src/utils.py

import pandas as pd
from src import google_maps_api
import ast
import numpy as np

import logging

logger = logging.getLogger(__name__)

def split_rectangle(high, low, split_type='vertical'):
    """
    Split a rectangle into two smaller rectangles.
    
    :param high: Tuple of the high point (lat, long) for top-left corner
    :param low: Tuple of the low point (lat, long) for bottom-right corner
    :param split_type: 'vertical' to split along longitude, 'horizontal' to split along latitude
    :return: Two rectangles, each defined by (lat, long) tuples for high and low points
    """
    
    high_lat, high_long = high
    low_lat, low_long = low
    
    if split_type == 'vertical':
        # Split along longitude
        midpoint_long = (high_long + low_long) / 2
        
        # Rectangle 1
        rec1_high = (high_lat, high_long)
        rec1_low = (low_lat, midpoint_long)
        
        # Rectangle 2
        rec2_high = (high_lat, midpoint_long)
        rec2_low = (low_lat, low_long)
        
    elif split_type == 'horizontal':
        # Split along latitude
        midpoint_lat = (high_lat + low_lat) / 2
        
        # Rectangle 1
        rec1_high = (high_lat, high_long)
        rec1_low = (midpoint_lat, low_long)
        
        # Rectangle 2
        rec2_high = (midpoint_lat, high_long)
        rec2_low = (low_lat, low_long)
        
    else:
        raise ValueError("Invalid split_type. Choose 'vertical' or 'horizontal'.")
    
    return {
        'rec1': {
            'high': rec1_high,
            'low': rec1_low
        },
        'rec2': {
            'high': rec2_high,
            'low': rec2_low
        }
    }

def fetch_location(search_list, area, bounary):
    places = []
    sub_bounary = split_rectangle(high=bounary['high'], low=bounary['low'], split_type='horizontal')
    for rec in ['rec1', 'rec2']:
        for search_text in search_list:
            paginate = True
            nextPageToken = None
            while paginate:
                location = {
                    "high_lat": sub_bounary[rec]['high'][0],
                    "high_long": sub_bounary[rec]['high'][1],
                    "low_lat": sub_bounary[rec]['low'][0],
                    "low_long": sub_bounary[rec]['low'][1],
                }
                logger.info(location)
                result, nextPageToken = google_maps_api.get_place(search_text, location=location, nextPageToken=nextPageToken)
                if result:
                    result = [{**r, "area": area, "category": search_text} for r in result]
                    places.extend(result)
                logger.info(f"{area + rec} - {search_text} - {len(result)}")
                if nextPageToken:
                    continue
                else:
                    paginate = False
    
    return places

def extract_name(x):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return None

    # Handle in-memory list of dicts directly
    if isinstance(x, list):
        return x[0].get('googleMapsUri') if x and isinstance(x[0], dict) else None

    # Handle string representation
    if isinstance(x, str):
        try:
            parsed_list = ast.literal_eval(x)  # Convert string to list
            return parsed_list[0]['googleMapsUri'] if parsed_list else None  # Extract 'name' from first dictionary
        except (ValueError, SyntaxError, IndexError, KeyError):
            return None

    return None

def extract_lat(x):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return None
    if isinstance(x, dict):
        return x.get('latitude')
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)['latitude']
        except (ValueError, SyntaxError, IndexError, KeyError):
            return None
    return None

def extract_lng(x):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return None
    if isinstance(x, dict):
        return x.get('longitude')
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)['longitude']
        except (ValueError, SyntaxError, IndexError, KeyError):
            return None
    return None

def extract_text(x):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return None
    if isinstance(x, dict):
        return x.get('text')
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)['text']
        except (ValueError, SyntaxError, IndexError, KeyError):
            return None
    return None

def clean_data(data) -> pd.DataFrame:
    """
    Cleans Google Maps API data.
    Accepts either a file path (str) or a pandas DataFrame directly.
    Passing a DataFrame directly is highly performant as it avoids CSV serialization/deserialization.
    """
    if isinstance(data, str):
        df = pd.read_csv(data)
    elif isinstance(data, pd.DataFrame):
        df = data.copy()
    else:
        raise ValueError("data must be a file path string or a pandas DataFrame")

    df['latitude'] = df.get('location', pd.Series(dtype=object)).apply(extract_lat)
    df['longitude'] = df.get('location', pd.Series(dtype=object)).apply(extract_lng)
    df['photo_link'] = df.get('photos', pd.Series(dtype=object)).apply(extract_name)
    df['name'] = df.get('displayName', pd.Series(dtype=object)).apply(extract_text)

    df['telephone'] = df.get('nationalPhoneNumber', pd.Series(dtype=object)).copy()
    df['google_maps_link'] = df.get('googleMapsUri', pd.Series(dtype=object)).copy()
    
    # Conditionally include rating or fill with NaNs if not present
    if 'rating' not in df.columns:
        df['rating'] = None

    # Conditionally include area and category or fill with NaNs if not present
    if 'area' not in df.columns:
        df['area'] = None
    if 'category' not in df.columns:
        df['category'] = None

    cols = ['name',
            'telephone', 
            'area',
            'category',
            'rating',
            'latitude',
            'longitude',
            'photo_link',
            'google_maps_link'
            ]

    # Filter to only columns that actually exist just in case, though we populated all above
    cols = [c for c in cols if c in df.columns]
    return df[cols].drop_duplicates()



def nearest_point_v2(df_points:pd.DataFrame, 
                     df_location:pd.DataFrame, 
                     location_col:str, 
                     df_point_coords_col:list=['latitude', 'longitude'], 
                     df_location_coords_col:list=['latitude', 'longitude'],
                     output_col:list=['nearest_location', 'distance_km']
                     )-> pd.DataFrame:
    from scipy.spatial import cKDTree
    points_coords = np.radians(df_points[df_point_coords_col].values)
    location_coords = np.radians(df_location[df_location_coords_col].values)
    tree = cKDTree(location_coords)
    distances, indices = tree.query(points_coords, k=1)
    df_points[output_col[0]] = df_location.iloc[indices][location_col].values
    df_points[output_col[1]] = distances * 6371 *1000
    return df_points