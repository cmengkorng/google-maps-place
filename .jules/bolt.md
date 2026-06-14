## 2023-10-27 - [Pandas CSV Serialization Overhead]
**Learning:** Writing raw JSON/dictionary structures to CSV and deserializing them with `ast.literal_eval` via Pandas `.apply()` introduces a severe performance bottleneck. Our benchmarks showed a ~28x speedup by keeping the data in memory.
**Action:** When extracting data from external APIs like Google Maps, handle and clean the data as an in-memory `pd.DataFrame` directly. Only save to CSV for fallback/raw retention, and do not reload the CSV back into Pandas for the cleaning pipeline.
