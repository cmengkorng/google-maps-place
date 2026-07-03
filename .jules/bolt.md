## 2024-05-24 - Avoid `ast.literal_eval` via native DataFrame processing
**Learning:** Saving nested dictionaries (like Google Maps API responses) to CSV stringifies the data. Loading it back and parsing it with `ast.literal_eval` incurs a massive performance penalty (~60x slower).
**Action:** When extracting data, pass the native dictionary/list structures directly via Pandas DataFrame and use safe `get()` extractors rather than writing to CSV and parsing strings back into objects. Ensure extraction helpers handle both native dicts and fallback string structures for backwards compatibility.
