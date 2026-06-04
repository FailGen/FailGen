To solve this problem, we need to validate the outputs of a series of events involving rebuilding broadcasting stations and querying the sum of reachable stations within specific city ranges. The solution must ensure that each output corresponds to the correct state of the stations after each event.

### Approach
1. **Problem Analysis**: Each station can broadcast to cities within its range if it is the highest station in that interval. We need to efficiently calculate the sum of reachable stations for each query after processing all events.

2. **Event Handling**: 
   - **Rebuild Event**: Update the height and range of a specific station.
   - **Query Event**: Calculate the sum of reachable stations within a given range.

3. **Validation**: After each event, ensure the output matches the expected results. This involves checking the sum of reachable stations against the correct values.

4. **Efficient Calculation**: Use a brute-force approach to update the reachability for each city after a rebuild event. For query events, sum the reachability values within the specified range.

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
    for i in range(1, n + 1):
        h[i] = 0
        w[i] = i
    
    b = [0] * (n + 2)
    
    def compute_b():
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
    
    def query(l, r):
        total = 0
        for j in range(l, r + 1):
            total += b[j]
        return total
    
    output = []
    for _ in range(q):
        p = int(data[idx])
        if p == 1:
            ci = int(data[idx+1])
            gi = int(data[idx+2])
            idx += 3
            current_max = max(h[1:n+1])
            h[ci] = current_max + 1
            w[ci] = gi
            compute_b()
        else:
            li = int(data[idx+1])
            ri = int(data[idx+2])
            idx += 3
            total = query(li, ri)
            output.append(str(total))
    
    print('\n'.join(output))

if __name__ == '__main__':
    main()
```

### Explanation
1. **Initialization**: Arrays `h` (heights) and `w` (ranges) are initialized for each city. The array `b` is used to store the number of reachable stations for each city.

2. **Compute Reachability**: The `compute_b` function iterates over each city and checks each possible station to determine if it can broadcast to that city. This ensures that we accurately count the number of reachable stations for each city.

3. **Query Handling**: The `query` function calculates the sum of reachable stations within a specified range by summing the values in the `b` array.

4. **Event Processing**: Each event is processed to update the `h` and `w` arrays accordingly. After each event, the reachability is updated, and queries return the correct sum of reachable stations.

This approach ensures that each event is processed correctly and efficiently, providing the expected output for each query.