The conditions that validate the output's correctness are based on the permutation's structure and the specific shift's LIS when the output is not -1. Here's the detailed explanation:

**Correct Output Conditions:**

1. **Output is -1:**
   - The permutation must be strictly increasing. This is because every cyclic shift of an increasing permutation has an LIS equal to the permutation's length, which exceeds `n`.

2. **Output is a specific k (not -1):**
   - The cyclic shift starting at index `k` must have an LIS value less than or equal to `n`. This ensures that the output is valid as per the problem's requirements.

These conditions ensure that the output is correct by verifying the permutation's properties and the specific shift's LIS when necessary.

### Final Answer

The function's output is correct if the following conditions are met:

1. If the output is `-1`, the permutation must be strictly increasing.
2. If the output is a specific index `k`, the cyclic shift starting at `k` must have an LIS ≤ `n`.

These conditions ensure the output is validated based on the permutation's structure and the specific shift's LIS.

```python
# Conditions to check for correct output
def check_conditions(permutation, n, found):
    if found == -1:
        # Check if permutation is strictly increasing
        for i in range(len(permutation) - 1):
            if permutation[i] >= permutation[i + 1]:
                return False
        return True
    else:
        # Compute the cyclic shift starting at 'found' and check LIS
        shifted = permutation[found:] + permutation[:found]
        lis = compute_lis(shifted)
        return lis <= n
```