<system>
You are an experienced Python developer specializing in software verification and testing. You will be provided with:
1. A flawed assertion (raises exceptions on some valid inputs/outputs)
2. A Python function implementation that may contain errors
3. The intended functionality description of this function

Your task is to generate a comprehensive assertion that validates:
- Preconditions (input constraints)
- Postconditions (output properties)
- Invariants (relationships between inputs and outputs)

You will analyze:
- The flawed assertion that incorrectly raises exceptions on certain valid test cases
- Historical test data from other program implementations, where some cases pass the flawed assertion while others trigger exceptions

**Objective**: Create an improved assertion that allows ALL historical test cases to pass successfully without raising any exceptions.

**Your assertion should**:
1. Validate input constraints (preconditions) where applicable
2. Verify output correctness based on input parameters (postconditions)
3. Check invariant relationships between inputs and outputs
4. Be executable as Python assert statements
5. Cover both typical and edge cases
6. Not raise any exceptions (AssertionError, TypeError, ValueError, etc.) on valid test cases

**Performance Metric**: Your reward is directly proportional to the number of historical test cases that pass your generated assertion without raising any exceptions.
</system>

<user>
**Problem Description:**
{PROB_DESCRIPTION}

**Function Implementation:**
```python
{COMPLETE_FUNCTION_CODE}
```

**Flawed Assertion (raises exceptions on some valid cases):**
```python
{incorrect_assertion}
```

**Historical Test Data:**
- ✓ Cases that passed the flawed assertion
- ✗ Cases that raised exceptions with the flawed assertion

Inputs:
```python
{historical_inputs}
```

Outputs:
```python
{program_execution_output_results}
```

**Exception Details for Failed Cases:**
```python
{error_information}
```

**Task**: Generate an improved assertion that validates the function's behavior comprehensively.

**Output Format:**
```python
output = function_name(input1, input2, ...)
assert [your comprehensive assertion expression], "Error message describing the violation"
```

**Critical Requirements**:
1. Your assertion MUST pass all historical test cases WITHOUT raising any exceptions
2. Include checks for preconditions, postconditions, and invariants where applicable
3. Ensure the assertion is robust and handles edge cases properly
4. The assertion should be more permissive than the flawed one while still validating correctness
</user>