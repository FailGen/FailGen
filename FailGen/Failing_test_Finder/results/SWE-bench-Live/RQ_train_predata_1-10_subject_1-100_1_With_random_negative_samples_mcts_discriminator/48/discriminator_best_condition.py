New Conditions:
1. The output must have exactly two keys: `'error_count'` and `'errors'`.
2. `'error_count'` must be an integer.
3. `'errors'` must be a list.
4. The value associated with `'errors'` must be a list.

These conditions ensure the output dictionary is correctly structured, distinguishing between correct and incorrect outputs based on key presence and value types.

```python
# Conditions as Python expressions
conditions = [
    (
        len(output.keys()) == 2 and
        'error_count' in output and
        'errors' in output and
        isinstance(output['error_count'], int) and
        isinstance(output['errors'], list)
    ),
    (
        len(output) == 2 and
        output.keys() == {'error_count', 'errors'} and
        isinstance(output['error_count'], int) and
        isinstance(output['errors'], list)
    )
]

# Explanation
These conditions ensure:
1. The output dictionary has exactly two keys: 'error_count' and 'errors'.
2. 'error_count' is an integer.
3. 'errors' is a list, ensuring the output structure is correct.
```