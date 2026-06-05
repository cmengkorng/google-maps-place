import pandas as pd
import ast
import time

# Create dummy data
data = []
for i in range(10000):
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

# Method 1: CSV and literal_eval (current)
start = time.time()
pd.DataFrame(data).to_csv("test_raw.csv", index=False)
df = pd.read_csv("test_raw.csv")

def extract_name_old(x):
    if pd.isna(x):
        return None
    try:
        parsed_list = ast.literal_eval(x)
        return parsed_list[0]['googleMapsUri'] if parsed_list else None
    except Exception:
        return None

df['latitude'] = df['location'].apply(lambda x: ast.literal_eval(x)['latitude'] if pd.notna(x) else None)
df['longitude'] = df['location'].apply(lambda x: ast.literal_eval(x)['longitude'] if pd.notna(x) else None)
df['photo_link'] = df['photos'].apply(extract_name_old)
df['name'] = df['displayName'].apply(lambda x: ast.literal_eval(x)['text'] if pd.notna(x) else None)
old_time = time.time() - start

# Method 2: In-memory (proposed)
start = time.time()
df2 = pd.DataFrame(data)

def extract_name_new(x):
    if isinstance(x, list) and len(x) > 0:
        return x[0].get('googleMapsUri')
    return None

df2['latitude'] = df2['location'].apply(lambda x: x.get('latitude') if isinstance(x, dict) else None)
df2['longitude'] = df2['location'].apply(lambda x: x.get('longitude') if isinstance(x, dict) else None)
df2['photo_link'] = df2['photos'].apply(extract_name_new)
df2['name'] = df2['displayName'].apply(lambda x: x.get('text') if isinstance(x, dict) else None)
new_time = time.time() - start

print(f"Old method: {old_time:.4f}s")
print(f"New method: {new_time:.4f}s")
print(f"Speedup: {old_time / new_time:.2f}x")
