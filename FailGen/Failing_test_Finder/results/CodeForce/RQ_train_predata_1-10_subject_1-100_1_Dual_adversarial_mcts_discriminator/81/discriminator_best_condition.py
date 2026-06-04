To solve this problem, we need to determine the number of ways to create a 'beautiful' composition of a tree based on given constraints. The solution involves using Cayley's formula for counting labeled trees and ensuring the constraints on the parity of vertex degrees are met.

### Approach
1. **Feasibility Check**: First, we need to verify if the given constraints can be satisfied. This involves checking if each color's count and mask constraints are valid.
2. **Cayley's Formula**: If the constraints are feasible, the number of valid trees (beautiful compositions) is given by Cayley's formula, which states that the number of labeled trees on `n` nodes is `n^(n-2) % MOD`, where `MOD` is `10^9 + 7`.

### Solution Code
```python
import sys
MOD = 10**9 + 7

def solve():
    input = sys.stdin.read().split()
    ptr = 0
    t = int(input[ptr])
    ptr += 1
    for _ in range(t):
        n = int(input[ptr])
        m = int(input[ptr+1])
        ptr += 2
        ci = list(map(int, input[ptr:ptr+n]))
        ptr += n
        mask = list(map(int, input[ptr:ptr+m]))
        ptr += m
        
        color_counts = [0] * (m + 1)
        for c in ci:
            color_counts[c] += 1
        
        feasible = True
        for c in range(1, m + 1):
            if color_counts[c] == 0:
                if mask[c-1] != 0:
                    feasible = False
                    break
            else:
                if mask[c-1] == 1 and color_counts[c] < 2:
                    feasible = False
                    break
        
        if not feasible:
            print(0)
            continue
        
        if n == 1:
            correct = 1 if all(mask[c] == 0 for c in range(m)) else 0
            print(correct)
            continue
        else:
            base = n
            power = n - 2
            res = 1
            for _ in range(power):
                res = (res * base) % MOD
            print(res)
            
solve()
```

### Explanation
1. **Reading Input**: The input is read and parsed into variables for the number of test cases, nodes, colors, vertex colors, and their respective parity masks.
2. **Feasibility Check**: For each test case, we check if the constraints can be satisfied. This involves ensuring that each color's count and mask constraints are valid.
3. **Cayley's Formula Application**: If the constraints are satisfied, we compute the number of valid trees using Cayley's formula, which is `n^(n-2) % MOD`. This formula efficiently counts the number of labeled trees for a given `n`.

This approach ensures that we correctly handle both feasible and infeasible cases, providing the correct count of beautiful compositions when possible.