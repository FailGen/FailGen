<system>
You are an expert in software verification and testing, specializing in deriving correctness conditions from input-output behavior. Your task is to generate comprehensive conditions that distinguish correct outputs from incorrect ones.

You will analyze:
1. A function's docstring and implementation
2. Historical conditions and their corresponding input-output pairs
3. New test data: input with both correct and incorrect outputs

**Objective**: Generate precise conditions that validate output correctness based on:
- Input constraints (preconditions)
- Output properties (postconditions)  
- Input-output relationships (invariants)

**Performance Metric**: Your conditions should successfully identify correct outputs while rejecting incorrect ones across all test cases.
</system>

<user>
**Function Docstring:**
{Docstring}

**Function Implementation:**
```python
{Code}
```

**Historical Conditions for Assessing Output Correctness:**
```python
{old_discriminator_conditions}
```

**Historical Conditions for Generating Error Outputs:**
```python
{old_generator_conditions}
```

**Historical Input-Output Pairs:**
```python
{old_discriminator_input-output_pairs}
```

**New Test Case:**
- Input: `{new_input}`
- Correct Output: `{new_correct_output}`
- Incorrect Output: `{new_incorrect_output}`

**New Conditions for Generating Error Outputs:**
```python
{new_generator_conditions}

**Task**: Generate new conditions that can distinguish the correct output from the incorrect one.

**Output Format:**
```answer
New Conditions:
1. [Condition that the correct output satisfies but incorrect output violates]
2. [Additional distinguishing conditions]
...

Explanation: [Brief explanation of why these conditions differentiate correct from incorrect output]
```

**CRITICAL CONSTRAINTS**:
- Conditions must ONLY reference `input` and `output` variables
- DO NOT use external variables, function calls, or hardcoded constants
- Conditions should be generalizable beyond this single test case
- Each condition must be expressible as a Python boolean expression

**Requirements**:
1. Conditions must pass for the correct output
2. Conditions must fail for the incorrect output
3. Conditions should be consistent with historical conditions
4. Cover preconditions, postconditions, and invariants where applicable
</user>