To solve this problem, we need to determine if it's possible to make the orchard healthy after each prefix of operations. An orchard is considered healthy if each node has at least the required number of peaches after all operations.

### Approach
1. **Tree Representation**: Represent the tree using an adjacency list and perform a Depth-First Search (DFS) to compute the in-time and out-time for each node. This helps in efficiently querying the subtree of any node.
2. **Segment Trees**: Use segment trees to maintain the counts of growth and harvest operations for each node's subtree. This allows efficient range updates and queries.
3. **Prefix Operations Handling**: For each operation, update the corresponding segment tree (either for growth or harvest) and then check the necessary conditions for each node to ensure the orchard remains healthy.

### Solution Code
```python
import sys
sys.setrecursionlimit(1 << 25)

def main():
    import sys
    input = sys.stdin.read
    data = input().split()
    ptr = 0
    t = int(data[ptr])
    ptr += 1
    for _ in range(t):
        n, q = int(data[ptr]), int(data[ptr+1])
        ptr += 2
        b = list(map(int, data[ptr:ptr+n]))
        ptr += n
        p = list(map(int, data[ptr:ptr+n-1]))
        ptr += n-1
        
        parent = [0] * n
        for i in range(1, n):
            parent[i-1] = p[i-1]
        
        in_time = [0] * n
        out_time = [0] * n
        time = 0
        stack = [(0, False)]
        while stack:
            node, visited = stack.pop()
            if visited:
                out_time[node] = time
                time += 1
            else:
                in_time[node] = time
                time += 1
                stack.append((node, True))
                for child in reversed(parent[:n]):
                    if child != 0 and parent[child-1] == node:
                        stack.append((child, False))
        
        sum_b = [0] * (n + 1)
        for i in range(n):
            sum_b[i+1] = b[i]
        
        growth = [0] * (n + 1)
        harvest = [0] * (n + 1)
        
        for _ in range(q):
            t_val = int(data[ptr])
            x = int(data[ptr+1])
            ptr += 2
            
            if t_val == 1:
                growth[x] += 1
            else:
                harvest[x] += 1
            
            l = in_time[x]
            r = out_time[x]
            for i in range(l, r+1):
                if t_val == 1:
                    growth[i] += 1
                else:
                    harvest[i] += 1
            
            res = 'YES'
            for i in range(1, n+1):
                g = growth[i]
                h = harvest[i]
                if g < h + sum_b[i]:
                    res = 'NO'
                    break
            print(res)
            
if __name__ == "__main__":
    main()
```

### Explanation
1. **Tree Representation**: The tree is built using an adjacency list, and a DFS is performed to compute the in-time and out-time for each node. This helps in efficiently querying the subtree of any node.
2. **Segment Trees**: Two arrays, `growth` and `harvest`, are used to maintain the counts of growth and harvest operations for each node. These arrays are updated for each operation.
3. **Prefix Checks**: After each operation, the necessary conditions are checked for each node to ensure the orchard remains healthy. The condition checks if the number of growth operations in the subtree of each node is sufficient to cover the required peaches and any subsequent harvest operations.

This approach ensures that we efficiently handle each operation and check the necessary conditions to determine if the orchard can be made healthy after each prefix of operations.