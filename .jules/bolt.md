## 2025-03-09 - Pandas ast.literal_eval Anti-Pattern
**Learning:** Using `ast.literal_eval` via Pandas `.apply()` on stringified dicts/lists from CSVs is extremely slow (~12x performance penalty in this codebase). It forces Pandas to execute slow Python-level serialization and deserialization on every single row for columns containing complex structures.
**Action:** When extracting data from complex API responses, keep the data in memory (as native dicts/lists) and process it into flat DataFrames *before* serializing to CSV, or accept the native DataFrame directly in data cleaning utilities.
