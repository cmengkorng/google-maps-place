import pandas as pd
from src import utils

# Test: In-memory dictionary handling with MULTIPLE photos to trigger the bug
data_in_memory = pd.DataFrame([{
    "location": {"latitude": 1.23, "longitude": 4.56},
    "photos": [{"googleMapsUri": "http://example.com/photo1"}, {"googleMapsUri": "http://example.com/photo2"}],
    "displayName": {"text": "Place Name"},
    "nationalPhoneNumber": "12345678",
    "googleMapsUri": "http://example.com/place",
    "area": "Area 1",
    "category": "Cat 1",
    "rating": 4.5
}])

try:
    res1 = utils.clean_data(data_in_memory)
    print("In-memory processing successful.")
    print(res1)
except Exception as e:
    print(f"FAILED with error: {repr(e)}")
