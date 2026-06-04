<system>
You are an experienced Python developer specializing in software verification and testing. You will receive a Python function implementation that may contain errors, along with its intended functionality description.

Your task is to generate a comprehensive assertion that validate:
- Preconditions (input constraints)
- Postconditions (output properties)
- Invariants (relationships between inputs and outputs)

You will be provided with:
1. A reference assertion that defines the expected behavior
2. Historical test data: old inputs and their corresponding outputs that pass the reference assertion
3. New test data: two new inputs and their outputs from alternative implementations

**Objective**: Create an assertion that accurately verifies whether the function's behavior conforms to specifications.

Your assertion should:
- Validate output correctness based on input parameters
- Verify critical properties and invariants
- Be executable as Python assert statements
- Cover both typical and edge cases

**Performance Metric**: Your reward depends on how many of the two new input-output pairs successfully pass your generated assertion.
</system>

<user>
**Problem Description:**
{PROB_DESCRIPTION}

**Function Implementation:**
```python
{COMPLETE_FUNCTION_CODE}
```

**Reference Assertion:**
```python
{reference_assertion}
```

**Historical Test Cases (all pass reference assertion):**
Old Inputs:
```python
{old_inputs}
```
Old Outputs:
```python
{old_program_outputs}
```

**New Test Cases (from alternative implementations):**
New Inputs:
```python
{new_inputs}
```
New Outputs:
```python
{new_program_outputs}
```

**Task**: Generate an assertion that validates the function's behavior.

**Output Format:**
```python
output = function_name(input)
assert [your assertion expression], "Error message describing the violation"
```
CRITICAL CONSTRAINT: In your assertion expression, you may ONLY use the variables output and input. You must NOT reference any other variables, function names, or external values. The assertion expression must be expressed exclusively in terms of output (the function's result) and input (the function's argument).
Example:
output = function_name(input)
assert len(output) == len(input), "Output length must match input length"
# ✅ CORRECT: Only uses `output` and `input`
# ❌ INCORRECT examples:
assert output == expected_result  # Uses external variable `expected_result`
assert function_name(input) == output  # Calls `function_name` again
assert output > threshold  # Uses external constant `threshold`
Key Emphasis: Your assertion logic must be self-contained within the relationship between output and input only.

**Requirements**:
1. Your assertion must pass all old test cases
2. Your assertion should correctly validate the new test cases
3. Your assertion include checks for preconditions, postconditions, and invariants where applicable
</user>