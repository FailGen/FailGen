To generate conditions that distinguish correct outputs from incorrect ones, we focus on the format of the output string when the function returns `ErrorReturnCode`. The correct output should be in the format `ErrorReturnCode_<number>`, where `<number>` is a valid integer. The incorrect output in the test case is a concatenation of the correct string, which does not match the expected format.

### New Conditions:
1. The output string must match the regex pattern `^ErrorReturnCode_([0-9]+)$`, ensuring it starts with `ErrorReturnCode_` followed by a valid integer.

### Explanation:
- The regex pattern `^ErrorReturnCode_([0-9]+)$` ensures that the output string starts with `ErrorReturnCode_` and is followed by one or more digits. This pattern correctly identifies the intended format for correct outputs.
- The incorrect output in the test case does not match this pattern because it contains the correct string repeated, making it invalid.

These conditions ensure that only outputs conforming to the specified format are considered correct, effectively distinguishing them from incorrect outputs.