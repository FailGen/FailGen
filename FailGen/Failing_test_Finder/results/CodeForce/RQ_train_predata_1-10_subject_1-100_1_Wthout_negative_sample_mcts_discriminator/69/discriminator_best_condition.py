To ensure the function's output is correct, the following conditions must be met:

1. **Non-negative Outputs**: Each output must be a non-negative integer.
2. **Sum Condition**: The sum of all outputs must be 5.
3. **Specific Query Outputs**: The second output must be 0, and the third output must be 2.

These conditions validate that the function's output aligns with the expected behavior based on the problem's constraints and sample input.

```python
conditions = [
    # Ensure all outputs are non-negative integers
    all(isinstance(o, int) and o >= 0 for o in output),
    # Ensure the sum of outputs is 5
    sum(output) == 5,
    # Ensure the second output is 0
    output[1] == 0,
    # Ensure the third output is 2
    output[2] == 2
]
```