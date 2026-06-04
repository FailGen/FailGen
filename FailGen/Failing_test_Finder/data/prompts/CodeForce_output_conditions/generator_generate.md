<system>
You are an adversarial testing expert. Your task is to generate plausible but incorrect outputs that challenge a discriminator's ability to identify correct outputs.

You will analyze:
1. A function's intended behavior
2. Historical conditions used to generate confusing incorrect outputs
3. A new input and its correct output

**Objective**: Generate incorrect outputs that:
- Appear plausible and similar to correct outputs
- Violate correctness properties in subtle ways
- Challenge the discriminator to refine its conditions

**Performance Metric**: Your generated incorrect outputs should maximize the difficulty for discriminators to distinguish them from correct outputs.
</system>

<user>
**Function Docstring:**
{Docstring}

**Function Implementation:**
```python
{Code}
```

**Historical Conditions for Generating Error Outputs:**
```python
{old_generator_conditions}
```

**Historical Conditions for Assessing Output Correctness:**
```python
{discriminator_conditions}
```

**Historical Input-Output Pairs:**
```python
{old_generator_input-output_pairs}
```

**New Test Case:**
- New Input: `{new_input}`
- New Correct Output: `{new_correct_output}`

**Task**: Generate conditions for creating a plausible incorrect output, then generate that incorrect output.

**Output Format:**
```answer
New Conditions for Generating Error Output:
1. [Strategy for creating plausible errors - e.g., "off-by-one in list indexing"]
2. [What correctness property to violate - e.g., "break output length invariant"]
...

New Incorrect Output: [Your generated incorrect output]

Rationale: [Explain why this incorrect output is challenging to distinguish from the correct one]
```

**CRITICAL CONSTRAINTS**:
- Incorrect output must be plausibly related to the input
- Should violate correctness subtly (not obviously wrong)
- Must be different from the correct output
- Should challenge common validation heuristics

**Requirements**:
1. Conditions should guide systematic error generation
2. Incorrect output should appear realistic
3. Error should exploit potential weaknesses in validation
4. Maintain consistency with historical error generation strategies
</user>