## 2024-06-18 - In-Memory Pandas Processing vs CSV Serialization
**Learning:** Saving raw API responses (lists of nested dicts) to CSV and reloading them with `ast.literal_eval` via Pandas introduces massive performance overhead. In-memory processing via passing a DataFrame directly reduces cleaning time by over 90%.
**Action:** Always process lists of dictionaries in memory directly in Pandas DataFrames instead of serializing to disk and deserializing stringified dicts back into dicts, while retaining raw CSV saving only as a passive backup.
