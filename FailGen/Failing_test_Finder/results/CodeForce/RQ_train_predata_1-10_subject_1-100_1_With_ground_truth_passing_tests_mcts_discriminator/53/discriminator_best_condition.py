To solve this problem, we need to determine if a given undirected graph has a "good" neighbor ordering. A neighbor ordering is considered good if for every simple cycle in the graph, the ordering satisfies either all edges in the cycle being consistently ordered in a clockwise or counter-clockwise manner.

### Approach
The approach to solve this problem involves checking if the graph is bipartite. A bipartite graph is a graph whose vertices can be divided into two distinct sets such that every edge connects a vertex from one set to the other. This property ensures that the graph can be effectively ordered in a way that satisfies the given neighbor ordering conditions.

The solution involves the following steps:
1. **Check Bipartiteness**: Use a BFS-based approach to determine if the graph is bipartite. This involves coloring each vertex with two colors and ensuring no two adjacent vertices share the same color.
2. **Construct Neighbor Ordering**: If the graph is bipartite, construct the neighbor ordering by grouping vertices based on their colors. All vertices of one color are listed first, followed by vertices of the other color.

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
                    v = queue.popleft()
                    for nei in adj[v]:
                        if color[nei] == -1:
                            color[nei] = color[v] ^ 1
                            queue.append(nei)
                        elif color[nei] == color[v]:
                            is_bipartite = False
                            break
                    if not is_bipartite:
                        break
                if not is_bipartite:
                    break
        
        if is_bipartite:
            print("YES")
            ordering = [[] for _ in range(n)]
            for u in range(n):
                if color[u] == 0:
                    ordering[0].append(u)
                else:
                    ordering[1].append(u)
            print(' '.join(map(str, ordering[0] + ordering[1])))
        else:
            print("NO")

if __name__ == "__main__":
    solve()
```

### Explanation
1. **Reading Input**: The input is read and parsed into the number of test cases, vertices, and edges for each test case.
2. **Graph Construction**: An adjacency list is constructed to represent the graph.
3. **Bipartiteness Check**: Using BFS, each vertex is colored alternately to check if the graph can be divided into two sets without conflicts. If any conflict is found, the graph is not bipartite.
4. **Ordering Construction**: If the graph is bipartite, vertices are grouped by their colors and ordered such that all vertices of one color come first, followed by the other color.
5. **Output**: The result for each test case is printed, indicating whether a good neighbor ordering exists and providing the order if it does.

This approach efficiently checks the bipartiteness of the graph and constructs the required neighbor ordering if possible, ensuring the solution is both correct and optimal.