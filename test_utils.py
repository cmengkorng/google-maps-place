import pandas as pd
import utils

# test with empty dataframe
df = pd.DataFrame([{"location": {"latitude": 1, "longitude": 2}, "displayName": {"text": "name"}}])
clean = utils.clean_data(df)
print(clean)
