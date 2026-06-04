**New Conditions:**

1. `'build_type'` must be a list that includes `'any'`.
2. For each key in `'compiler'`, its value must be a list that includes `'any'`.

**Explanation:**
- The first condition ensures that when there are nested subsettings, the leaf values (like `build_type`) still include `'any'` where appropriate.
- The second condition ensures that any nested configurations within `'compiler'` also maintain the flexibility of including `'any'` values.

These conditions work in conjunction with the historical conditions to ensure that the output is both structurally correct and maintains the necessary flexibility for arbitrary values where required.