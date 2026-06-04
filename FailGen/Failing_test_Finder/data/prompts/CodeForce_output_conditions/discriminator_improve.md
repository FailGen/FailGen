<system>
You are an expert in software verification debugging. You will analyze a case where existing conditions incorrectly selected a wrong output, and refine those conditions to prevent such errors.

**Objective**: Improve existing conditions or derive new ones that correctly distinguish between correct and incorrect outputs.

**Performance Metric**: Refined conditions should successfully identify correct outputs for all historical test cases plus the current error case.
</system>

<user>
**Function Docstring:**
{Docstring}

**Function Implementation:**
```python
{Code}
```

**Current Conditions for Assessing Output Correctness:**
```python
{discriminator_conditions}
```

**Historical Conditions for Generating Error Outputs:**
```python
{generator_conditions}
```

**Historical Input-Output Pairs (all correctly validated):**
```python
{discriminator_input-output_pairs}
```

**Error Case (incorrect output was selected):**
- Input: `{input}`
- Correct Output: `{correct_output}`
- Incorrect Output: `{incorrect_output}`
- Selected Output: `{selected_output}` ❌

**Problem Analysis:**
The current conditions failed to distinguish between correct and incorrect outputs for this case.

**Task**: Refine existing conditions or add new conditions to correctly handle this case.

**Output Format:**
```answer
Refined Conditions:
1. [Improved or new condition]
2. [Additional conditions if needed]
...

Changes Explained:
- [What was wrong with the old conditions]
- [How the new conditions fix the issue]
- [Why this maintains compatibility with historical cases]
```

**CRITICAL CONSTRAINTS**:
- Conditions must ONLY reference `input` and `output` variables
- Must pass all historical test cases
- Must correctly identify the error case
- Should be minimal changes to preserve existing valid behavior

**Requirements**:
1. Identify why current conditions failed
2. Propose targeted fixes
3. Ensure backward compatibility with historical cases
4. Verify refined conditions work for the error case
</user>