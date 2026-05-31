## 2024-05-18 - [Optimization] Avoiding string serialization + parsing overhead

**Learning:** Data from the Google Maps API comes natively as dicts/lists, but `main.py` was immediately saving to CSV and then reloading the CSV to be processed by `utils.clean_data`. This resulted in the API dicts/lists being cast to strings, followed by a very expensive `ast.literal_eval` to convert the strings back to dicts/lists for parsing. This unnecessary process adds significant processing time.
**Action:** Instead of saving and then parsing back from the CSV, passed the dict/list `DataFrame` directly to `utils.clean_data()`. In addition, updated `utils.clean_data()` to utilize dictionary `.get()` logic which resulted in an almost 5x speedup for data cleaning and prevents I/O reloading.
