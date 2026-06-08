## 2024-06-08 - [Avoid Serialization in Pandas for Google Maps API Data]
**Learning:** Writing complex Google Maps API dictionary responses to a CSV and reading them back with `ast.literal_eval` per row is extremely slow and causes significant performance bottlenecks.
**Action:** Always clean and process JSON-like dictionary data in memory using Pandas DataFrames before saving to disk. Update data cleaning utility functions to accept DataFrames instead of file paths to enable high-performance memory processing while maintaining backward compatibility.
