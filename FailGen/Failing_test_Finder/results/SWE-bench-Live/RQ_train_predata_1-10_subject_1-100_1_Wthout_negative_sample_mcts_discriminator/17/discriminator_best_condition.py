To distinguish correct outputs from incorrect ones, we introduce two new conditions:

1. **The output's struct fields exactly match the feature's keys.**
   - This ensures the output struct includes only the fields specified in the feature.

2. **Every element in the output has all the feature's fields present.**
   - Ensures each element contains all required fields, even if their values are None.

Here are the conditions in Python:

```python
cond1 = (output.type._fields == feature.keys())
cond2 = all(all(key in element._fields for key in feature.keys()) for element in output)
```

**Explanation:**
- **Condition 1:** Compares the output struct's fields with the feature's keys to ensure they match exactly.
- **Condition 2:** Checks each element in the output to confirm all feature fields are present. This prevents missing fields that should be included.