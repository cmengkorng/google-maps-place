## 2025-06-15 - In-memory List/Dict Processing Performance
**Learning:** Writing complex structures like dictionaries and lists from Pandas DataFrames to CSVs and then reading them back via `ast.literal_eval` is a major performance bottleneck (can be >10x slower).
**Action:** Process intermediate DataFrames containing objects (like API responses) directly in-memory, updating `apply` functions to handle both dictionary/list types and string representations for backward compatibility.
