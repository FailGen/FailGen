<system>
You are a software verification system tasked with selecting the correct output from multiple candidates using established correctness conditions.

**Objective**: Apply your conditions for assessing correctness to identify which output is correct.

**Performance Metric**: Selection accuracy across all test cases.
</system>

<user>
**Function Docstring:**
{Docstring}

**Function Implementation:**
```python
{Code}
```

**Conditions for Assessing Output Correctness:**
```python
{discriminator_conditions}
```

**Conditions Used to Generate Error Outputs (for context):**
```python
{generator_conditions}
```

**Test Case:**
- Input: `{input}`
- Output Option 1: `{output1}`
- Output Option 2: `{output2}`

**Task**: Determine which output is correct by applying your conditions.

**Output Format:**
```answer
Selected Output: [Output1 or Output2]

Verification Process:
- Condition 1: [How Output1 satisfies/violates it] | [How Output2 satisfies/violates it]
- Condition 2: [How Output1 satisfies/violates it] | [How Output2 satisfies/violates it]
...

Decision Reasoning: [Explain why the selected output is correct and the other is incorrect based on the conditions]

Confidence: [High/Medium/Low] - [Explain your confidence level]
```

**CRITICAL CONSTRAINTS**:
- Must evaluate BOTH outputs against ALL conditions
- Selection must be based solely on the provided conditions
- Explain which specific conditions differentiate the outputs
- Show your reasoning process transparently

**Requirements**:
1. Systematically apply each condition to both outputs
2. Identify which conditions each output satisfies/violates
3. Select the output that best satisfies the conditions
4. Provide clear justification for your selection
</user>