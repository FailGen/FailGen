To distinguish correct outputs (-1) from incorrect ones (k), we can use the following conditions based on the function's output:

1. **Correct Output Condition (returns -1):**
   - The permutation is such that every possible cyclic shift has an LIS greater than n.
   - This can be expressed as:
     ```python
     condition = (found == -1)
     ```

2. **Incorrect Output Condition (returns k):**
   - There exists at least one cyclic shift with an LIS ≤ n.
   - This can be expressed as:
     ```python
     condition = (found != -1)
     ```

These conditions are directly based on the function's output and accurately distinguish correct from incorrect results.

**Answer:**

New Conditions:
1. `found == -1`  
   This condition is true when the permutation has no cyclic shift with LIS ≤ n, indicating a correct output of -1.

2. `found != -1`  
   This condition is true when there exists at least one cyclic shift with LIS ≤ n, indicating an incorrect output.

**Explanation:**
- The condition `found == -1` captures cases where the function correctly identifies that no valid shift exists.
- The condition `found != -1` captures cases where the function returns a specific index k, indicating an invalid shift was found.