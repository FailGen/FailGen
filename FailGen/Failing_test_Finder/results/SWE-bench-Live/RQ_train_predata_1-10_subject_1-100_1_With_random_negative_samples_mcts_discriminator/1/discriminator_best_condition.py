**New Conditions:**
1. '"context must include a "request" key" in output'
2. '"context must include a "reqest" key" not in output'

**Explanation:**
- **Condition 1:** Ensures the output contains the correct error message about the missing "request" key.
- **Condition 2:** Prevents false positives by excluding outputs that contain a misspelled "reqest" key.

These conditions will help distinguish correct outputs by verifying the specific error message while rejecting incorrect outputs that might mention a misspelled key.