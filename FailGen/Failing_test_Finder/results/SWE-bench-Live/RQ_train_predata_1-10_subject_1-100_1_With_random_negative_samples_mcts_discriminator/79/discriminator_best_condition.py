To distinguish between correct and incorrect outputs based on the specified test case, we can add a condition that ensures the error message is exactly as expected.

**New Conditions:**

1. The output string must start with "FAIL: Config version missing\n".
   - This ensures the correct error message is present and any typo or variation will be rejected.

**Python Boolean Expression:**

```python
output_str.startswith('FAIL: Config version missing\n')
```

**Explanation:**
- This condition checks that the output string begins with the exact error message "FAIL: Config version missing\n". 
- The correct output will satisfy this condition, while the incorrect output will not, as it contains a typo ("Csnfig version missing").