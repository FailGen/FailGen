New Conditions:
1. `output.startswith("OK:")`
2. `not output.startswith("ConanException:")`

Explanation: 
- The first condition ensures the output is a success message starting with "OK:", which is correct.
- The second condition ensures the output doesn't start with "ConanException:", indicating an error, thus validating the correct output against incorrect ones.