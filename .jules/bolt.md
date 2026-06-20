## 2026-06-20 - [Pandas isna() with Lists]
**Learning:** Using `pd.isna()` directly on lists or dictionaries within Pandas `apply` functions raises a `ValueError`. This often occurs when processing in-memory complex objects instead of serialized strings.
**Action:** Always check for NaN safely when dealing with potential object columns using `if isinstance(x, float) and pd.isna(x):` or `if x is None:`.

## 2026-06-20 - [CSV Serialization Bottleneck]
**Learning:** Serializing a list of dictionaries to a CSV string and then immediately using `ast.literal_eval` to parse it back into dictionaries is an extreme performance bottleneck (observed ~32x slowdown).
**Action:** When a Pandas DataFrame contains nested objects (lists/dicts), try to process the data in-memory before saving raw data to avoid stringification and reparsing.
