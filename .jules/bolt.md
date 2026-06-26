## 2026-06-26 - In-Memory Pandas Processing for API Results
**Learning:** Found a specific performance bottleneck where the Google Maps API results (list of dictionaries) were serialized to a raw CSV file and then read back into a DataFrame, requiring expensive string evaluation (`ast.literal_eval`) to parse out nested properties.
**Action:** Always prefer passing objects (e.g. lists of dicts or DataFrames) directly into data cleaning utility functions in memory instead of reading and writing to intermediate files, saving expensive deserialization steps.
