New Conditions:
1. `if name and any(keyword in name.lower() for keyword in ["secret", "api_key", "token", "private_key", "client_secret", "password"])`:
   - **Condition**: The parameter's Name contains a sensitive keyword.
   - **Explanation**: This condition checks if the parameter's Name contains any of the sensitive keywords that indicate a potential hardcoded or sensitive value. If so, it returns "FAILED" as the output, ensuring that any parameter with a sensitive Name is rejected regardless of the Value.

This condition helps distinguish correct outputs by ensuring that parameters with sensitive Names are immediately flagged as incorrect, even if their Values appear valid.