
## 2025-02-28 - Avoid Serialization for In-Memory Pandas Processing
**Learning:** The previous implementation serialized intermediate Google Maps API results to CSV and immediately deserialized them, relying heavily on `ast.literal_eval` to parse stringified lists and dictionaries within the Pandas DataFrame. This unnecessary serialization/deserialization cycle was extremely slow and resource-intensive.
**Action:** When passing data between components (like API fetchers and data cleaners), always try to pass native Python/Pandas objects directly in-memory. If file backups are necessary, write to the file asynchronously or branch the data flow, but continue using the raw data structures to populate the working DataFrames.
