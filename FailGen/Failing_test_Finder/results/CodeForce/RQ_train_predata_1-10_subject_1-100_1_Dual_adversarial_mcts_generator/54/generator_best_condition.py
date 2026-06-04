To solve this problem, we need to determine if a given graph is "good" by checking if it can be ordered into a neighbor ordering that satisfies specific conditions related to bipartitioning. If the graph is bipartite, we need to provide a valid neighbor ordering; otherwise, we should output "NO".

### Approach
1. **Bipartite Check**: Use BFS to determine if the graph is bipartite. This involves coloring the graph using two colors and ensuring no two adjacent vertices have the same color.
2. **Neighbor Ordering**: For each vertex, collect its neighbors based on their color group. If the graph is bipartite, each vertex's neighbors must all belong to the same group.
3. **Output**: If the graph is bipartite, output "YES" followed by the valid neighbor ordering. If not, output "NO".

### Solution Code
```python
import sys
from collections import deque

def solve():
    input = sys.stdin.read().split()
    ptr = 0
    t = int(input[ptr])
    ptr += 1
    for _ in range(t):
        n = int(input[ptr])
        m = int(input[ptr+1])
        ptr +=2
        adj = [[] for _ in range(n)]
        for __ in range(m):
            u = int(input[ptr])
            v = int(input[ptr+1])
            ptr +=2
            adj[u].append(v)
            adj[v].append(u)
        color = [-1] * n
        is_bipartite = True
        for u in range(n):
            if color[u] == -1:
                queue = deque()
                queue.append(u)
                color[u] = 0
                while queue:
                    current = queue.popleft()
                    for neighbor in adj[current]:
                        if color[neighbor] == -1:
                            color[neighbor] = color[current] ^ 1
                            queue.append(neighbor)
                        elif color[neighbor] == color[current]:
                            is_bipartite = False
                            break
                    if not is_bipartite:
                        break
                if not is_bipartite:
                    break
        if not is_bipartite:
            print("NO")
            for u in range(n):
                print(' '.join(map(str, adj[u])))
            continue
        else:
            print("YES")
            for u in range(n):
                group0 = []
                group1 = []
                for v in adj[u]:
                    if color[v] == 0:
                        group0.append(v)
                    else:
                        group1.append(v)
                if not group0 and not group1:
                    continue
                if group0 and group1:
                    print("NO")
                    for v in adj[u]:
                        print(v, end=' ')
                    print()
                    break
                print(' '.join(map(str, group0 + group1 if group0 else group1)))
            else:
                for u in range(n):
                    print(' '.join(map(str, adj[u])))

if __name__ == "__main__":
    solve()
```

### Explanation
- **Bipartite Check**: The BFS-based coloring ensures each vertex is colored alternately. If any two adjacent vertices have the same color, the graph is not bipartite.
- **Neighbor Ordering**: For each vertex, collect its neighbors based on their color group. If a vertex has neighbors from both groups, the graph is not bipartite.
- **Output Handling**: If the graph is bipartite, print "YES" followed by the valid neighbor ordering. If not, print "NO" and the adjacency list.

This approach efficiently checks for bipartiteness and ensures the correct neighbor ordering, providing a solution that handles both bipartite and non-bipartite graphs appropriately.