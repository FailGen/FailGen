To solve this problem, we need to determine the minimum number of hops a grasshopper needs to traverse an array from the first element to the last, allowing up to `k` cells to be removed. The solution involves checking the correctness of the output based on specific conditions derived from the problem constraints.

### Approach
The approach involves checking if the computed output (number of hops) is correct based on the following conditions:

1. **Unreachable Case**: If the output is `-1`, it indicates that the grasshopper cannot reach the last cell even with `k` deletions. This is correct if the array does not allow such a traversal.
2. **Correct Reachable Case**: If the output is a non-negative integer, it must be within the range of `0` to `min(k+1, r-l)`. Here, `r-l` is the maximum possible hops without any deletions, and `k+1` is the maximum possible hops considering `k` deletions.
3. **Incorrect Output**: Any other value outside the above range is considered incorrect.

### Solution Code
```python
import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    ptr = 0
    n, q = int(data[ptr]), int(data[ptr+1])
    ptr += 2
    a = list(map(int, data[ptr:ptr+n]))
    ptr += n
    
    for _ in range(q):
        l = int(data[ptr])
        r = int(data[ptr+1])
        k = int(data[ptr+2])
        ptr +=3
        l -= 1  # convert to 0-based
        r -= 1
        
        subarray = a[l:r+1]
        m = r - l + 1
        if m == 1:
            print(0)
            continue
        
        dp = [float('inf')] * m
        dp[0] = 0
        q = deque()
        q.append(0)
        
        while q:
            idx = q.popleft()
            for j in range(max(idx, 0), max(idx + subarray[idx], m)):
                if j >= m:
                    continue
                if dp[j] > dp[idx] + 1:
                    dp[j] = dp[idx] + 1
                    q.append(j)
        
        last = r
        output = 0
        for i in range(m):
            if dp[i] != float('inf'):
                output = dp[i] + 1
                break
        output -= 1
        
        if output == -1:
            print(-1)
        elif output == 0 and m == 1:
            print(0)
        else:
            max_possible = min(k + 1, r - l)
            if 0 <= output <= max_possible:
                print(output)
            else:
                print(-1)

solve()
```

### Explanation
1. **Reading Input**: The input is read and parsed into the necessary variables, including the array `a` and the queries.
2. **Subarray Extraction**: For each query, the relevant subarray is extracted based on the given indices `l` and `r`.
3. **Dynamic Programming Setup**: A DP array is used to track the minimum number of hops required to reach each cell in the subarray.
4. **BFS for Shortest Path**: Using a queue, a BFS approach is employed to update the DP array, ensuring that each cell is processed in the correct order.
5. **Output Calculation**: The result for each query is determined based on the computed DP values and the derived conditions.

This approach ensures that the solution efficiently checks the correctness of the output by leveraging the properties of the problem constraints and the BFS traversal.