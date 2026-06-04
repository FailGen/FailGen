To determine if a graph has a "good neighbor ordering," we need to check two main conditions:

1. **Bipartiteness Check:** The graph must be bipartite, which means it can be divided into two sets such that no two vertices within the same set are adjacent.
2. **Neighbor Grouping Condition:** Each vertex's neighbors must all belong to the same partition (either all in group 0 or all in group 1).

These conditions ensure that the graph can have a valid good neighbor ordering.

### Approach

1. **Bipartiteness Check:**
   - Use BFS to color the graph with two colors. If we encounter a conflict where a vertex is found to be in the same color as one of its neighbors, the graph is not bipartite.

2. **Neighbor Grouping Condition:**
   - For each vertex, verify that all its neighbors in the output are from the same partition. This ensures that the neighbor ordering is valid according to the problem's requirements.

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
        m = int(input[ptr + 1])
        ptr += 2
        adj = [[] for _ in range(n)]
        for __ in range(m):
            u = int(input[ptr])
            v = int(input[ptr + 1])
            ptr += 2
            adj[u].append(v)
            adj[v].append(u)
        
        # Check if the graph is bipartite
        color = [-1] * n
        is_bipartite = True
        for u in range(n):
            if color[u] == -1:
                color[u] = 0
                q = deque()
                q.append(u)
                while q:
                    current = q.popleft()
                    for v in adj[current]:
                        if color[v] == -1:
                            color[v] = color[current] ^ 1
                            q.append(v)
                        elif color[v] == color[current]:
                            is_bipartite = False
                            break
                    if not is_bipartite:
                        break
                if not is_bipartite:
                    break
        
        # Check if all neighbors of each vertex are in the same group
        all_same_group = True
        for u in range(n):
            neighbors = adj[u]
            if not neighbors:
                continue
            first_color = color[neighbors[0]]
            for v in neighbors:
                if color[v] != first_color:
                    all_same_group = False
                    break
            if not all_same_group:
                break
        
        if not is_bipartite or not all_same_group:
            print("NO")
        else:
            # Construct correct ordering
            ordering = [[] for _ in range(n)]
            for u in range(n):
                group0 = []
                group1 = []
                for v in adj[u]:
                    if color[v] == 0:
                        group0.append(v)
                    else:
                        group1.append(v)
                ordering[u] = group0 + group1
            print("YES")
            for u in range(n):
                print(' '.join(map(str, ordering[u])) + ' ')
        
solve()
```

### Explanation

1. **Bipartiteness Check:**
   - We use BFS to color the graph. If we find any two adjacent vertices with the same color, the graph is not bipartite.

2. **Neighbor Grouping Condition:**
   - For each vertex, we check if all its neighbors are from the same partition. This ensures that the neighbor ordering is valid.

By combining these checks, we can determine if the graph has a good neighbor ordering and construct it if it exists.