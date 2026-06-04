To solve this problem, we need to determine if there exists a sequence of cup heights that matches the given differences between the tallest and shortest cups in each consecutive triplet. The solution must ensure that each triplet adheres to the specified height differences and that all heights are within the range [0, 1018].

### Approach
1. **Initialization**: Start with the first two elements of the height sequence set to 0 and the first triplet difference respectively.
2. **Iterative Construction**: For each subsequent element, try to construct the height based on the previous two elements and the current triplet difference. There are four possible candidates for each height adjustment that we check:
   - Adding the current triplet difference to the previous element.
   - Subtracting the current triplet difference from the previous element.
   - Adding the current triplet difference to the element before the previous one.
   - Subtracting the current triplet difference from the element before the previous one.
3. **Validation**: After constructing the sequence, verify each triplet to ensure it meets the specified difference constraint. If any triplet fails, the solution is deemed impossible.
4. **Range Check**: Ensure that each constructed height is within the valid range [0, 1018].

### Solution Code
```python
def solve():
    import sys
    n, C = map(int, sys.stdin.readline().split())
    w = list(map(int, sys.stdin.readline().split()))
    
    if n == 3:
        print("YES")
        print(0, w[0], 0)
        return
    
    h = [0] * n
    h[1] = w[0]
    
    for i in range(2, n):
        current_h_i_minus2 = h[i-2]
        current_h_i_minus1 = h[i-1]
        candidates = [
            current_h_i_minus2 + w[i-2],
            current_h_i_minus2 - w[i-2],
            current_h_i_minus1 + w[i-2],
            current_h_i_minus1 - w[i-2]
        ]
        found = False
        for candidate in candidates:
            if candidate >= 0 and candidate <= 1018:
                triplet = [current_h_i_minus2, current_h_i_minus1, candidate]
                triplet_max = max(triplet)
                triplet_min = min(triplet)
                if triplet_max - triplet_min == w[i-2]:
                    h[i] = candidate
                    found = True
                    break
        if not found:
            print("NO")
            return
    
    # Verify all constraints
    valid = True
    for i in range(n - 2):
        current_triplet = h[i:i+3]
        current_max = max(current_triplet)
        current_min = min(current_triplet)
        if current_max - current_min != w[i]:
            valid = False
            break
    if valid:
        print("YES")
        print(' '.join(map(str, h)))
    else:
        print("NO")
    return

solve()
```

### Explanation
- **Initialization**: The first two elements are set to 0 and the first triplet difference to start the sequence.
- **Iterative Construction**: For each subsequent element, four possible candidates are generated based on the previous two elements and the current triplet difference. Each candidate is checked to ensure it lies within the valid range and correctly adjusts the triplet difference.
- **Validation**: After constructing the sequence, each triplet is checked to ensure it meets the specified difference constraint. If any triplet fails, the solution is deemed impossible.
- **Range Check**: Each constructed height is checked to ensure it lies within the valid range [0, 1018], ensuring the solution is valid and meets all constraints.

This approach efficiently constructs the sequence while ensuring all constraints are met, providing a correct solution or identifying if no valid sequence exists.