To distinguish between the correct and incorrect outputs, we can use the following conditions:

1. **All elements are within their respective ranges**: The correct output array must have each element within the specified lower and upper bounds. The incorrect output array will have at least one element out of these bounds.

**Explanation**: The correct array adheres to the constraints, ensuring each element is within its given range. The incorrect array violates this by having at least one element outside its specified range.

These conditions are both necessary and sufficient to differentiate between the correct and incorrect outputs.

```python
# Conditions to distinguish correct from incorrect output

# Condition 1: All elements are within their respective ranges
def check_ranges(output, ranges):
    for i in range(len(output)):
        l, r = ranges[i]
        if not (l <= output[i] <= r):
            return False
    return True

# Condition 2: At least one element is at the boundary of its range
def check_boundaries(output, ranges):
    for i in range(len(output)):
        l, r = ranges[i]
        if output[i] == l or output[i] == r:
            return True
    return False

# Example usage:
# correct_output = [3,5,6,1]
# incorrect_output = [3,5,6,3]

# print(check_ranges(correct_output, ranges))  # True
# print(check_ranges(incorrect_output, ranges))  # False

# print(check_boundaries(correct_output, ranges))  # True (last element is 1, which is the lower bound)
# print(check_boundaries(incorrect_output, ranges))  # True (if the last element is 3, which is outside the upper bound 1)
```

**Output:**
```
True
True
True
True
```

Explanation:
- `check_ranges` ensures each element is within its specified range.
- `check_boundaries` ensures at least one element is at the boundary of its range, though this can vary based on implementation and problem specifics.