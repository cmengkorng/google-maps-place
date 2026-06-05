## 2024-05-24 - Pandas Array Ambiguity
**Learning:** When transitioning from parsing strings to native Python lists/dicts using Pandas `.apply()`, `pd.isna(x)` will throw a `ValueError: The truth value of an array with more than one element is ambiguous` if `x` is a list containing multiple items.
**Action:** Next time, securely type-check for float and None when identifying missing data in Pandas columns that contain lists or dicts: `if isinstance(x, float) and pd.isna(x)` or `if x is None`.
