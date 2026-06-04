To distinguish between correct and incorrect outputs, we need to check if the output string contains the specific pattern indicating the correct default usage. The correct output uses the pattern `'*'`, while an incorrect output mistakenly uses another pattern, which is identified by the absence of `'pattern="*"'` in the output string.

**New Conditions:**

1. The output string contains `'pattern="*"'`.

**Explanation:**

- The correct output is generated when the pattern is set to `'*'`, which is detected by the presence of `'pattern="*"'` in the output string.
- An incorrect output mistakenly uses another pattern, which is identified by the absence of `'pattern="*"'` in the output string.

```python
New Conditions:
1. 'pattern="*"' in output
```

This condition ensures that only the correct output, which uses the default pattern `'*'`, is validated, while all other outputs are rejected.