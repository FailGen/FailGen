**New Test Case:**

**New Input:**
```
100 20
```

**New Incorrect Output:**
```
! 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
```

**Rationale:**
This output is designed to look plausible by following the correct format (exclamation mark followed by space-separated integers) but violates the uniqueness requirement. Each relative position must be unique, and having all positions as zero clearly breaks this rule.