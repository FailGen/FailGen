To distinguish between correct and incorrect outputs, we can check if the output string starts with "Exception:".

**New Condition:**
1. `output.startswith("Exception:")`

This condition will be true for incorrect outputs and false for correct outputs.

**Explanation:**
The condition checks if the output string begins with "Exception:". In the correct case, the function returns a success message without "Exception:", so the condition fails. In the incorrect case, the function raises an error which is caught and converted to an exception message starting with "Exception:", so the condition passes. This effectively distinguishes between correct and incorrect outputs based on the output string content.