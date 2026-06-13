
## 2024-05-18 - [In-memory DataFrame Processing for Google Maps API Results]
**Learning:** The codebase processes Google Maps API data. Historically, dictionaries returned from the API were serialized into strings inside CSV columns, then later deserialized using `ast.literal_eval`. Passing a Pandas DataFrame directly in-memory instead of a file round-trip avoids this extremely costly double conversion.
**Action:** When working with the output of external APIs and lists/dicts, process them in memory with DataFrames first before writing the result to file, and handle both string and native dict inputs in `utils.clean_data` to ensure backward compatibility.
