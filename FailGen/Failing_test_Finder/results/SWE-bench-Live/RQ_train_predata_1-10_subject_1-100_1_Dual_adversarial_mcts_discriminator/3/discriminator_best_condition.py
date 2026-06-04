To distinguish correct outputs from incorrect ones, we focus on the class name structure of the exceptions. The correct output uses `ErrorReturnCode_` as a prefix, while the incorrect one uses `SignalExceptionSIG_`.

**New Conditions:**
1. The output class name must start with `ErrorReturnCode_` and not start with `SignalException_`.

**Explanation:**
- The correct output's class name starts with `ErrorReturnCode_`, ensuring it's an instance of `ErrorReturnCode`.
- The incorrect output's class name starts with `SignalExceptionSIG_`, which is checked against the correct prefix, thus failing the condition.