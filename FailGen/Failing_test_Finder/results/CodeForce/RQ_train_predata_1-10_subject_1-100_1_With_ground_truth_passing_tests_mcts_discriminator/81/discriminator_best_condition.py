To solve this problem, we need to count the number of ways to create a "beautiful" tree structure based on given constraints. The tree must be a spanning tree, and each vertex's degree must satisfy specific parity conditions based on its color.

### Approach
1. **Input Reading and Initialization**: Read the number of vertices and colors, followed by the vertex colors and their required degree parity conditions.
2. **Validity Check**: Ensure that each color appears at least once in the tree. Additionally, the sum of the number of vertices for each color that requires an odd degree must be even.
3. **Product Calculation**: For each color, compute the product of combinations to account for how vertices can be connected to satisfy the degree parity conditions.
4. **Result Calculation**: If the tree is valid, compute the number of valid trees using the product of combinations and adjust for the number of vertices.

### Solution Code
```python
import sys
from math import comb
MOD = 10**9 + 7

def solve():
    n, m = map(int, sys.stdin.readline().split())
    ci = list(map(int, sys.stdin.readline().split()))
    mask = list(map(int, sys.stdin.readline().split()))
    
    color_counts = {}
    for c in ci:
        if c in color_counts:
            color_counts[c] += 1
        else:
            color_counts[c] = 1
    
    # Check if all colors are present
    valid = True
    for c in mask:
        if mask[c] == 1 and c not in color_counts:
            valid = False
            break
    
    if not valid:
        print(0)
        return
    
    # Check sum of color counts for colors with mask 1
    total_parity = 0
    for c in mask:
        if mask[c]:
            total_parity += color_counts.get(c, 0)
    
    if (total_parity % 2) != 0:
        print(0)
        return
    
    if n == 1:
        if all(mask[c] == 0 for c in mask):
            print(1)
        else:
            print(0)
        return
    
    # Compute the product
    product = 1
    for c in color_counts:
        cnt = color_counts[c]
        product *= comb(cnt, cnt - 1)
        product %= MOD
    
    result = ((n - 2) * product) % MOD
    print(result)

solve()
```

### Explanation
1. **Input Reading**: The code reads the input values, including the number of vertices, colors, vertex colors, and their required degree parities.
2. **Validity Check**: The code ensures each color is present and that the sum of vertices for colors requiring odd degrees is even.
3. **Product Calculation**: For each color, the product of combinations is computed to determine how vertices can be connected while satisfying the degree parity constraints.
4. **Result Calculation**: The result is computed by multiplying the product of combinations by `(n-2)`, adjusted for modular arithmetic.

This approach efficiently checks the validity of the tree structure and calculates the number of valid configurations using combinatorial methods.