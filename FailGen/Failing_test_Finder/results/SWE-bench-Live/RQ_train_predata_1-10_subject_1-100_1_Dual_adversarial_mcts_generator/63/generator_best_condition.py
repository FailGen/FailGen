**New Conditions for Generating Error Output:**
1. The user passes an invalid argument that doesn't fit into any known error condition but could result in a misleading output.

**New Incorrect Output:**
```
Found 0 pkg/version matching pattern 'invalid'
```

**Rationale:**
This incorrect output is challenging because the user mistakenly used an invalid argument (`--invalid`) which the function mistakenly treats as the pattern. The output is plausible because the function defaults to `*` only when no pattern is specified, but in this case, an invalid argument is passed, leading to an unintended pattern. The discriminator would need to recognize that this is a misuse of the command-line arguments rather than a genuine error.