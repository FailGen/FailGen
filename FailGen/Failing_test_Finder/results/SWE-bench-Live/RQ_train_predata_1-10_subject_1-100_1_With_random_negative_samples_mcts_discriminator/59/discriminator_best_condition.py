To distinguish between correct and incorrect outputs, we can use the following conditions based on the output string:

**New Conditions:**
1. The output string starts with "OK: " and consists of exactly one line.
   ```python
   output.startswith("OK: ") and len(output.split('\n')) == 1
   ```
   This ensures that the correct output is a single line starting with "OK: ".

2. The output string either does not start with "OK: " or has more than one line.
   ```python
   not (output.startswith("OK: ") and len(output.split('\n')) == 1)
   ```
   This identifies incorrect outputs, which either don't have the success message or have additional lines.

**Explanation:**
- The first condition ensures that only the correct success message is accepted.
- The second condition flags any output that doesn't meet the success criteria, covering both error messages and other incorrect formats.
- These conditions are generalizable and don't rely on external variables or hardcoded values, making them robust across different test cases.