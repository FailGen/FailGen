To address the problem, we need to generate conditions that can distinguish correct outputs from incorrect ones in the context of broadcasting stations and their reachability. The key is to ensure that the sum of reachabilities over a query range matches the expected value and that rebuilding operations correctly maintain station reachability.

### Approach
The solution involves two main conditions to verify the correctness of the output:

1. **Sum Condition**: The sum of the reachabilities (b[j]) over the specified range [li, ri] must match the expected output value. This ensures that the total number of stations that can broadcast to each city in the range is correct.

2. **Rebuild Condition**: When a station is rebuilt, its new height must be strictly higher than the previous maximum height in its range. This ensures that the rebuilding operation correctly updates the station's reachability without affecting other stations' reachability incorrectly.

### Solution Code
```python
import sys

def main():
    import sys
    input = sys.stdin.read
    data = input().split()
    idx = 0
    
    n = int(data[idx])
    q = int(data[idx+1])
    idx += 2
    
    h = [0] * (n + 2)
    w = [0] * (n + 2)
    
    for i in range(1, n+1):
        h[i] = 0
        w[i] = i
    
    b = [0] * (n + 2)
    
    def update_b():
        for j in range(1, n+1):
            b[j] = 0
            for i in range(1, j + 1):
                if i <= j <= w[i]:
                    valid = True
                    for k in range(i + 1, j + 1):
                        if h[k] >= h[i]:
                            valid = False
                            break
                    if valid:
                        b[j] += 1
    
    output = []
    
    for _ in range(q):
        p = int(data[idx])
        idx += 1
        
        if p == 1:
            ci = int(data[idx])
            gi = int(data[idx+1])
            idx += 2
            current_max = max(h[1:n+1])
            h[ci] = current_max + 1
            w[ci] = gi
            update_b()
            total = sum(b[li:ri+1])
            output.append(total)
        else:
            li = int(data[idx])
            ri = int(data[idx+1])
            idx += 2
            total = sum(b[li:ri+1])
            output.append(total)
    
    print('\n'.join(map(str, output)))

if __name__ == '__main__':
    main()
```

### Explanation
1. **Reading Input**: The input is read all at once and split into a list of strings for efficient processing.
2. **Initialization**: Arrays for station heights (`h`), broadcasting ranges (`w`), and reachability counts (`b`) are initialized.
3. **Update Reachability**: The `update_b` function recalculates the reachability for each city after any change in station heights or ranges.
4. **Handling Events**: For each event, if it's a rebuild, the station's height is updated, and reachability is recalculated. For query events, the sum of reachabilities over the specified range is computed and stored.
5. **Output**: The results of each query are collected and printed at the end.

This approach ensures that both the sum of reachabilities and the correctness of rebuilding operations are verified, providing a comprehensive solution to the problem.