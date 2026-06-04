To solve this problem, we need to determine the number of ways to create a beautiful composition of a tree based on given colors and parity constraints. The solution involves checking several conditions to ensure the output is correct.

### Approach
1. **Initial Checks**: Verify if the colors and masks are feasible. For each color, if the number of nodes is zero, the mask must also be zero. If a color has only one node and the mask is 1, it's impossible to form a tree, so the result is zero.
2. **Sum of Parities**: Ensure that the sum of the product of each color's count and its mask is even. This is because the total sum of degrees in a tree is always even.
3. **Number of Valid Trees**: If all conditions are met, calculate the number of valid trees using Cayley's formula, which states that the number of labeled trees on `n` nodes is `n^(n-2)`. However, if all masks are zero, the count is divided by 2.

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
        n, m = int(input[ptr]), int(input[ptr+1])
        ptr +=2
        ci = list(map(int, input[ptr:ptr+n]))
        ptr +=n
        mask = list(map(int, input[ptr:ptr+m]))
        ptr +=m
        
        color_counts = [0]*(m+1)
        for c in ci:
            color_counts[c] +=1
        
        feasible = True
        for c in range(1, m+1):
            cnt = color_counts[c]
            if cnt ==0:
                if mask[c-1] !=0:
                    feasible = False
                    break
            else:
                if mask[c-1] ==1 and cnt <2:
                    feasible = False
                    break
        
        if not feasible:
            print(0)
            continue
        
        total_parity = 0
        for c in range(1, m+1):
            if mask[c-1] ==1:
                total_parity += color_counts[c]
        if total_parity %2 != (2*(n-1)) %2:
            print(0)
            continue
        
        if n ==1:
            all_zero = True
            for c in range(1, m+1):
                if mask[c-1] !=0:
                    all_zero = False
                    break
            if all_zero:
                print(1)
            else:
                print(0)
            continue
        
        # Calculate n^(n-2) mod MOD
        base = n
        exp = n-2
        res = 1
        while exp >0:
            if exp %2 ==1:
                res = (res * base) % MOD
            base = (base * base) % MOD
            exp = exp //2
        
        # Check if all masks are 0
        all_zero = True
        for c in range(1, m+1):
            if mask[c-1] !=0:
                all_zero = False
                break
        if all_zero:
            res = res // 2
        
        print(res % MOD)

solve()
```

### Explanation
1. **Reading Input**: The input is read and parsed into the number of test cases, and for each test case, the number of vertices, colors, color assignments, and masks are read.
2. **Color Counting**: The count of each color is determined to ensure feasibility checks.
3. **Feasibility Check**: For each color, checks are performed to ensure that if a color has nodes, the mask constraints are satisfied.
4. **Parity Check**: The sum of the product of each color's count and its mask is checked to ensure it matches the parity of the total degrees in the tree.
5. **Tree Count Calculation**: Using Cayley's formula, the number of valid trees is calculated. If all masks are zero, the result is halved.

This approach ensures that the solution is both efficient and correct by leveraging combinatorial properties and parity constraints.