
## 2023-10-27 - Avoid unnecessary string serialization/deserialization for dataframe intermediate steps
**Learning:** In the data pipeline, saving complex dictionary and list objects within Pandas DataFrames to CSVs immediately converts them to strings. When read back in during the next step, these strings must be slow-parsed via `ast.literal_eval()`, increasing processing time 10x or more.
**Action:** Pass pandas DataFrames with native python objects (dicts/lists) directly between functions/steps where possible, allowing immediate key access (`dict.get()`). Save raw CSVs as an independent side-effect rather than a mandatory middle-step in the pipeline.
