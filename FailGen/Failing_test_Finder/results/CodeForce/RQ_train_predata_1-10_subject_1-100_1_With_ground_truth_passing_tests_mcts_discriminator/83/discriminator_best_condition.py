To distinguish correct outputs from incorrect ones, the following conditions must be met:
1. Each bi must have a valid range (x_min[i] ≤ x_max[i]).
2. Each first difference y constraint must have feasible values (y_min[i] ≤ y_max[i]).
3. The initial feasible ranges for b1 and d2 must be non-empty.

```python
conditions = [
    # Check if any bi has invalid range
    all(x_min[i] <= x_max[i] for i in range(n)),
    # Check if any first difference constraint is invalid
    all(y_min[i] <= y_max[i] for i in range(n-1)),
    # Check if initial feasible ranges for b1 and d2 are non-empty
    (low_b1 <= high_b1) and (low_d2 <= high_d2)
]
```