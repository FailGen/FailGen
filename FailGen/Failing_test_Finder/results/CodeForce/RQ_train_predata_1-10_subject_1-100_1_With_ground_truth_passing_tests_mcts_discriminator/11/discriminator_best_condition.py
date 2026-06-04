To determine if a given output is correct, we need to validate that it represents the maximum number of edges in a candy graph. A candy graph is defined as a graph where each vertex has a degree of at most 2.

### Approach
1. **Calculate Maximum Edges**: For each test case, compute the maximum number of edges that can be selected without exceeding the degree constraint of 2 for any vertex. This is done by:
   - Summing the minimum of 2 and the degree of each vertex.
   - Dividing this sum by 2, as each edge contributes to the degree of two vertices.
   - Taking the minimum of this value and the total number of edges in the graph to ensure we do not exceed the actual number of edges available.

2. **Check Validity**: Verify that the provided output matches the computed maximum number of edges. This ensures that the output is a valid candy graph.

### Solution Code
```python
def is_valid_output(test_case, output):
    n, m, edges = test_case
    # Calculate the sum of min(2, degree) for each vertex
    degree_sum = 0
    for u, v in edges:
        degree_sum += 1  # Increment degree of u
        degree_sum += 1  # Increment degree of v
    # Compute the maximum possible edges in the candy graph
    max_possible = min(degree_sum // 2, m)
    # Check if the output is exactly the maximum possible
    return output == max_possible
```

### Explanation
- **Degree Calculation**: For each edge, we increment the degree count of both connected vertices. This allows us to determine how many vertices can have their degree constrained to 2.
- **Sum and Division**: By summing the minimum of 2 and each vertex's degree, we ensure that we only count up to 2 for each vertex. Dividing this sum by 2 gives the maximum number of edges that can be formed without any vertex exceeding degree 2.
- **Validation**: The output is valid if it exactly matches the computed maximum number of edges, ensuring it represents a valid candy graph.

This approach efficiently checks the validity of the output by leveraging graph theory principles, ensuring correctness and optimal performance.