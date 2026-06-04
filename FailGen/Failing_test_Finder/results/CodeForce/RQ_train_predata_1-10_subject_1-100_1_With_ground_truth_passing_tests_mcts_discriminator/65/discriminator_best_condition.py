To solve this problem, we need to determine if the output of a program is correct based on specific conditions related to broadcasting stations in cities. The program manages broadcasting stations in cities, where each station can broadcast to a certain range of cities under specific conditions. The task is to validate the output by checking if the reachability of each city by the broadcasting stations is accurate.

### Approach
The approach involves simulating the behavior of the broadcasting stations and verifying the reachability of each city. The key steps are:

1. **Initialization**: Each city starts with a height of 0 and a broadcasting range of 1.
2. **Update Operations**: When a station is rebuilt, its height is set to be strictly higher than all stations in its new range. This ensures that it can broadcast to its range.
3. **Reachability Check**: After each update or query, we check if each city in the query range is reachable by any broadcasting station that meets the specified conditions.
4. **Validation**: For each query, we determine if the sum of reachable cities matches the expected output. If it does, the output is considered correct; otherwise, it is incorrect.

### Solution Code
```python
import sys

def main():
    data = sys.stdin.read().split()
    idx = 0
    n = int(data[idx])
    q = int(data[idx+1])
    idx += 2
    
    # Initialization
    h = [0] * (n + 2)  # 1-based indexing
    w = [0] * (n + 2)
    for i in range(1, n + 1):
        h[i] = 0
        w[i] = i
    
    # Function to check reachability for station rebuilds
    def is_rebuild_correct(ci, gi):
        if ci + 1 > ci + gi:
            return True
        current_max = max(h[ci + 1:ci + gi + 1])
        return h[ci] > current_max
    
    # Function to compute b array
    def compute_b():
        b = [0] * (n + 2)
        for j in range(1, n + 1):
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
        return b
    
    output = []
    
    for _ in range(q):
        p = int(data[idx])
        idx += 1
        if p == 1:
            ci = int(data[idx])
            gi = int(data[idx+1])
            idx += 3
            # Rebuild the station
            if gi == 0:
                current_max = 0
            else:
                current_max = max(h[ci + 1:ci + gi + 1] if (ci + 1) <= (ci + gi) else [])
            if h[ci] <= current_max:
                output.append("Incorrect output")
            else:
                # Update the station
                h[ci] = current_max + 1
                w[ci] = gi
                # Update reachability
                b = compute_b()
                total = sum(b[li:ri + 1] if li <= ri else [0] for li, ri in [(1, 1), (1, 1)] if li <= ri)
                output.append(str(total))
        else:
            li = int(data[idx])
            ri = int(data[idx+1])
            idx += 3
            # Compute b for the current state
            b = compute_b()
            total = sum(b[li:ri + 1] if li <= ri else [0] for li, ri in [(li, ri)] if li <= ri)
            output.append(str(total))
    
    print('\n'.join(output))

if __name__ == '__main__':
    main()
```

### Explanation
1. **Initialization**: Each city starts with a height of 0 and a range of 1. This sets up the initial state of the broadcasting stations.
2. **Update Operations**: When a station is rebuilt, its height is updated to be strictly higher than all stations in its new range. This ensures that the station can broadcast to its new range.
3. **Reachability Check**: After each update or query, we compute the reachability of each city. This is done by checking if each city can be reached by any station that meets the specified conditions.
4. **Validation**: For each query, we determine if the sum of reachable cities matches the expected output. If it does, the output is considered correct; otherwise, it is incorrect.

This approach ensures that we accurately validate the output by simulating the behavior of the broadcasting stations and checking the reachability of each city.