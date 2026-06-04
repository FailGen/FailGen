**New Conditions to Distinguish Correct from Incorrect Outputs**

1. The number of errors is greater than zero for incorrect outputs, indicating invalid actions.
2. The error messages contain specific patterns indicating formatting or syntax issues, such as "Invalid action detected: 's3: GetObject' (should have no space)".
3. The error messages align with the validation logic, focusing on allowed characters, service names, and permission formats.

**Explanation:**

These conditions ensure that correct outputs have no errors, while incorrect ones show specific error messages tied to validation failures. This approach helps distinguish between correct and incorrect outputs by focusing on the structure and content of error messages.