To distinguish correct outputs from incorrect ones, we can create a condition that ensures the output is exactly the expected message when no errors are present. This condition will validate that the function returns the correct output format without any additional information.

**New Condition:**
```python
condition = output == "OK: config_obj=None, config_file=/tmp/config.yaml, error_msg=None"
```

**Explanation:**
This condition checks whether the output string matches the expected format for a successful configuration. It ensures that the function returns "OK: ..." with the correct configuration details and no error messages when no errors are present. This helps distinguish correct outputs from incorrect ones by verifying the exact format of the output string.