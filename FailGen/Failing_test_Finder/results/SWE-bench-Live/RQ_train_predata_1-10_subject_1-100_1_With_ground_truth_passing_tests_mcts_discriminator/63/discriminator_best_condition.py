To ensure the function returns the correct output for valid inputs and distinguishes it from incorrect outputs, we can rely on the output string being exactly "Found 0 pkg/version matching pattern '*'. This condition is applied universally across all test cases, including the new test case `['-c']`.

**New Conditions:**

1. The output string must be exactly "Found 0 pkg/version matching pattern '*'.

**Explanation:**
- This condition ensures that the function returns the correct message when no matches are found. It applies to all valid inputs and differentiates correct outputs from incorrect ones by checking the precise output string.

**Python Condition:**
```python
output == "Found 0 pkg/version matching pattern '*'"
```

This condition is sufficient to validate correct outputs and reject incorrect ones, as demonstrated by the provided test cases.