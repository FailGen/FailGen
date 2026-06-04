To distinguish correct from incorrect outputs, we can use the following conditions:

1. **Correct Output Condition**: The output string starts with "OK: " followed by exactly three key-value pairs, each in the form "key=value". These keys are "config", "config_file", and "error_msg".

2. **Incorrect Output Condition**: The output string starts with "FAIL: " followed by exactly one value.

These conditions ensure that only correctly formatted outputs are considered correct and others are marked as incorrect.

```python
import re

def determine_output_status(output):
    correct_pattern = re.compile(r'^OK: \s*config=(\S+)\s*,\s*config_file=(\S+)\s*,\s*error_msg=(\S+)\s*$')
    incorrect_pattern = re.compile(r'^FAIL: \s*(.*)\s*$')
    
    correct_output = bool(correct_pattern.match(output))
    incorrect_output = bool(incorrect_pattern.match(output))
    
    return correct_output, incorrect_output
```