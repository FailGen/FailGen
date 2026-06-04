Based on the analysis, here are the conditions that distinguish correct outputs from incorrect ones:

New Conditions:
1. For dates with a weekday of 4 (Friday) or 5 (Saturday), the function should return False if the weekend list does not include them.
2. For all other weekdays, the function should correctly return True if the weekday is in the weekend list and False otherwise.

Explanation:
These conditions ensure that the function behaves correctly for all dates, especially focusing on Friday and Saturday where the inversion occurred. The first condition checks if the function adheres to the correct behavior for these specific weekdays, while the second condition ensures correct behavior for all other dates.