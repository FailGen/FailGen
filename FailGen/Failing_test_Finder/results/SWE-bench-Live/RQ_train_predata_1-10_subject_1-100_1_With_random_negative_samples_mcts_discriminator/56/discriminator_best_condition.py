To distinguish between correct and incorrect outputs, we need to ensure that the output conf keys adhere to the input constraints. The correct output must only contain keys that exist in the input and must not introduce any unintended copy suffix keys.

**New Conditions:**

1. **Exact Key Presence:** All keys in the output must exactly match the keys in the input.
2. **Copy Suffix Check:** No key in the output can end with `_copy` unless it is explicitly present in the input.

These conditions ensure that the output remains consistent with the input and does not introduce any unintended changes.

**Answer:**

New Conditions:
1. Every key in the output must be present in the parsed input.
2. No key in the output can end with `_copy` unless it is present in the parsed input.

These conditions ensure that the output is consistent with the input and does not introduce any unintended keys.