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
        raise ValueError(
            "Invalid split_type. Choose 'vertical' or 'horizontal'.")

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
    sub_bounary = split_rectangle(
        high=bounary['high'],
        low=bounary['low'],
        split_type='horizontal')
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
                response = google_maps_api.get_place(
                    search_text, location=location, nextPageToken=nextPageToken)

                if response is None:
                    break

                result, nextPageToken = response

                if result:
                    result = [{**r, "area": area, "category": search_text}
                              for r in result]
                    places.extend(result)
                logger.info(f"{area + rec} - {search_text} - {len(result)}")
                if nextPageToken:
                    continue
                else:
                    paginate = False

    return places


def extract_name(x):
    if (isinstance(x, float) and pd.isna(x)) or x is None:
        return None
    if isinstance(x, str):
        try:
            parsed_list = ast.literal_eval(x)  # Convert string to list
            return parsed_list[0].get('googleMapsUri') if parsed_list and isinstance(
                parsed_list[0], dict) else None  # Extract 'name' from first dictionary
        except (ValueError, SyntaxError, IndexError, KeyError, TypeError, AttributeError):
            return None
    elif isinstance(x, list):
        try:
            return x[0].get('googleMapsUri') if x and isinstance(
                x[0], dict) else None
        except (IndexError, AttributeError):
            return None
    return None


def _extract_field(x, key):
    if (isinstance(x, float) and pd.isna(x)) or x is None:
        return None
    if isinstance(x, str):
        try:
            parsed = ast.literal_eval(x)
            return parsed.get(key) if isinstance(parsed, dict) else None
        except (ValueError, SyntaxError, TypeError, AttributeError):
            return None
    elif isinstance(x, dict):
        return x.get(key)
    return None


def clean_data(data_input) -> pd.DataFrame:
    """
    Cleans Google Maps places data.
    Accepts either a string (file path) or a pandas DataFrame.
    Processing in-memory DataFrames is significantly faster as it avoids ast.literal_eval overhead.
    """
    if isinstance(data_input, str):
        df = pd.read_csv(data_input)
    elif isinstance(data_input, pd.DataFrame):
        df = data_input.copy()
    else:
        raise ValueError(
            "clean_data expects a file path (str) or a pandas DataFrame")

    if df.empty:
        return df

    # Safely extract nested fields
    if 'location' in df.columns:
        df['latitude'] = df['location'].apply(
            lambda x: _extract_field(x, 'latitude'))
        df['longitude'] = df['location'].apply(
            lambda x: _extract_field(x, 'longitude'))
    else:
        df['latitude'] = None
        df['longitude'] = None

    if 'photos' in df.columns:
        df['photo_link'] = df['photos'].apply(extract_name)
    else:
        df['photo_link'] = None

    if 'displayName' in df.columns:
        df['name'] = df['displayName'].apply(
            lambda x: _extract_field(x, 'text'))
    else:
        df['name'] = None

    # Handle optional columns gracefully
    df['telephone'] = df['nationalPhoneNumber'].copy(
    ) if 'nationalPhoneNumber' in df.columns else None
    df['google_maps_link'] = df['googleMapsUri'].copy(
    ) if 'googleMapsUri' in df.columns else None
    df['area'] = df['area'] if 'area' in df.columns else None
    df['category'] = df['category'] if 'category' in df.columns else None
    df['rating'] = df['rating'] if 'rating' in df.columns else None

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

    # Ensure all columns exist before selecting to prevent KeyErrors on
    # empty/partial datasets
    missing_cols = [col for col in cols if col not in df.columns]
    for col in missing_cols:
        df[col] = None

    return df[cols].drop_duplicates()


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
