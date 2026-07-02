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
                api_response = google_maps_api.get_place(search_text, location=location, nextPageToken=nextPageToken)
                if api_response is None:
                    break
                result, nextPageToken = api_response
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
    if isinstance(x, str):
        try:
            parsed_list = ast.literal_eval(x)
        except (ValueError, SyntaxError):
            return None
    else:
        parsed_list = x

    if isinstance(parsed_list, list) and parsed_list:
        try:
            return parsed_list[0].get('googleMapsUri')
        except AttributeError:
            pass
    return None


def _extract_dict_key(x, key):
    if x is None or (isinstance(x, float) and pd.isna(x)):
        return None
    if isinstance(x, str):
        try:
            val = ast.literal_eval(x)
        except (ValueError, SyntaxError):
            return None
    else:
        val = x
    if isinstance(val, dict):
        return val.get(key)
    return None


def clean_data(data) -> pd.DataFrame:
    """
    Cleans Google Maps location data.
    Accepts either a string (file path) or a pandas DataFrame directly
    to avoid slow ast.literal_eval overhead when processing raw dictionaries in memory.
    """
    if isinstance(data, str):
        df_clean = pd.read_csv(data)
    else:
        df_clean = data.copy()

    if df_clean.empty or 'location' not in df_clean.columns:
        df_clean['latitude'] = None
        df_clean['longitude'] = None
    else:
        df_clean['latitude'] = df_clean['location'].apply(lambda x: _extract_dict_key(x, 'latitude'))
        df_clean['longitude'] = df_clean['location'].apply(lambda x: _extract_dict_key(x, 'longitude'))

    if 'photos' in df_clean.columns:
        df_clean['photo_link'] = df_clean['photos'].apply(extract_name)
    else:
        df_clean['photo_link'] = None

    if 'displayName' in df_clean.columns:
        df_clean['name'] = df_clean['displayName'].apply(lambda x: _extract_dict_key(x, 'text'))
    else:
        df_clean['name'] = None

    df_clean['telephone'] = df_clean['nationalPhoneNumber'] if 'nationalPhoneNumber' in df_clean.columns else None
    df_clean['google_maps_link'] = df_clean['googleMapsUri'] if 'googleMapsUri' in df_clean.columns else None
    df_clean['rating'] = df_clean['rating'] if 'rating' in df_clean.columns else None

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

    for col in cols:
        if col not in df_clean.columns:
            df_clean[col] = None

    return df_clean[cols].drop_duplicates()


def nearest_point_v2(df_points: pd.DataFrame,
                     df_location: pd.DataFrame,
                     location_col: str,
                     df_point_coords_col: list = ['latitude', 'longitude'],
                     df_location_coords_col: list = ['latitude', 'longitude'],
                     output_col: list = ['nearest_location', 'distance_km']
                     ) -> pd.DataFrame:
    from scipy.spatial import cKDTree
    points_coords = np.radians(df_points[df_point_coords_col].values)
    location_coords = np.radians(df_location[df_location_coords_col].values)
    tree = cKDTree(location_coords)
    distances, indices = tree.query(points_coords, k=1)
    df_points[output_col[0]] = df_location.iloc[indices][location_col].values
    df_points[output_col[1]] = distances * 6371 * 1000
    return df_points
