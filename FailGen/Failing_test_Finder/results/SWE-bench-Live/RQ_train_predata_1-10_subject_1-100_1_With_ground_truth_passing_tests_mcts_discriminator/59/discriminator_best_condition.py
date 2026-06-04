New Conditions:
1. output.startswith('OK: no version range in ') and output.endswith('\n')

Explanation: 
This condition checks that the output string starts with "OK: no version range in " and ends with a newline character, indicating a successful parsing without any version range errors. If both conditions are met, the output is correct. If either condition fails, the output is incorrect.