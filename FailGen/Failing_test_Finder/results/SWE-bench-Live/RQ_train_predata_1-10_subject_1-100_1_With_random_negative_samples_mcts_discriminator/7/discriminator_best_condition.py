Based on the analysis of the function's behavior and the provided test cases, here are the new conditions that can distinguish correct outputs from incorrect ones:

1. **Check for Scenario and Output Alignment**
   - If the scenario is "success" and the output is `True`, it indicates a correct behavior.
   - **Condition:** `test_input[0]['scenario'] == "success" and output == True`

2. **Check for Known Error Scenarios**
   - If the scenario is either "connect_error" or "dns_error", the function should return `False`.
   - **Condition:** `test_input[0]['scenario'] in ["connect_error", "dns_error"]`

3. **Check for HTTP 500 Error Scenario**
   - If the scenario is "http_500" and the output is `False`, it confirms the function correctly handled a non-2xx response.
   - **Condition:** `test_input[0]['scenario'] == "http_500" and output == False`

These conditions ensure that the function's output is validated against known scenarios, helping to distinguish correct behavior from incorrect outputs.