import pandas as pd
from src import utils

# Test 1: In-memory dictionary handling
data_in_memory = pd.DataFrame([{
    "location": {"latitude": 1.23, "longitude": 4.56},
    "photos": [{"googleMapsUri": "http://example.com/photo"}],
    "displayName": {"text": "Place Name"},
    "nationalPhoneNumber": "12345678",
    "googleMapsUri": "http://example.com/place",
    "area": "Area 1",
    "category": "Cat 1",
    "rating": 4.5
}])

res1 = utils.clean_data(data_in_memory)
print("In-memory processing successful.")
print(res1)

# Test 2: CSV parsing handling (backwards compatibility)
data_in_memory.to_csv("test_compat.csv", index=False)
res2 = utils.clean_data("test_compat.csv")
print("CSV string processing successful.")
print(res2)
