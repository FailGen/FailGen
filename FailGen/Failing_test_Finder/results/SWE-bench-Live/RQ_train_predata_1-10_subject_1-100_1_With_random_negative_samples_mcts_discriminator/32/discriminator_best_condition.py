**New Conditions:**

1. `'before_remove'` in output and output['before_remove'] == 4
2. `'root_stale_after_child_stale'` in output and output['root_stale_after_child_stale'] == True
3. `'after_remove'` in output and output['after_remove'] == 3
4. The output dictionary contains only the keys `'before_remove'`, `'root_stale_after_child_stale'`, and `'after_remove'`, with no additional or missing keys.

**Explanation:**

These conditions ensure that the output dictionary for the 'demo' test case is correct by:
- Checking that specific numeric values are present and correct.
- Verifying that the root Figure's stale state is correctly updated after a child's stale state is set.
- Ensuring the output is a dictionary with exactly the expected keys, preventing typos or extra keys that would indicate an incorrect output.