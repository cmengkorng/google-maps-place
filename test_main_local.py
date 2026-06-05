import pandas as pd
from src import utils

data = []
for i in range(10):
    data.append({
        "location": {"latitude": 1.23, "longitude": 4.56},
        "photos": [{"googleMapsUri": "http://example.com/photo"}],
        "displayName": {"text": "Place Name"},
        "nationalPhoneNumber": "12345678",
        "googleMapsUri": "http://example.com/place",
        "area": "Area 1",
        "category": "Cat 1",
        "rating": 4.5
    })

df = pd.DataFrame(data)

def extract_name(x):
    if isinstance(x, list) and len(x) > 0:
        return x[0].get('googleMapsUri')
    return None

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df['latitude'] = df['location'].apply(lambda x: x.get('latitude') if isinstance(x, dict) else None)
    df['longitude'] = df['location'].apply(lambda x: x.get('longitude') if isinstance(x, dict) else None)
    df['photo_link'] = df['photos'].apply(extract_name)
    df['name'] = df['displayName'].apply(lambda x: x.get('text') if isinstance(x, dict) else None)

    # In case columns are missing, gracefully add them to avoid KeyError
    for col in ['nationalPhoneNumber', 'googleMapsUri', 'area', 'category', 'rating']:
        if col not in df.columns:
            df[col] = None

    df['telephone'] = df['nationalPhoneNumber'].copy()
    df['google_maps_link'] = df['googleMapsUri'].copy()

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
    return df[cols].drop_duplicates()

print(clean_data(df))
