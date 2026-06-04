To solve this problem, we need to compute the sum of diameters for all intervals `[l, r]` in a given tree. The diameter of an interval is defined as the longest path between any two nodes within that interval. 

### Approach
1. **Tree Representation**: The tree is represented using an adjacency list. Each node's neighbors are stored in a list for efficient traversal.
2. **Breadth-First Search (BFS)**: For each node `u`, we perform a BFS to compute the shortest distance from `u` to all other nodes. This helps in efficiently determining the distances between any two nodes.
3. **Distance Matrix**: We maintain a distance matrix where `dist[u][v]` holds the shortest distance between nodes `u` and `v` computed using BFS.
4. **Sum of Diameters**: For each interval `[l, r]`, we compute the maximum distance between any two nodes within the interval. This maximum distance is the diameter of that interval. We sum these diameters for all intervals to get the final result.

### Solution Code
```python
import sys
from collections import deque

def main():
    input = sys.stdin.read().split()
    ptr = 0
    n = int(input[ptr])
    ptr += 1
    
    if n == 0:
        print(0)
        return
    
    adj = [[] for _ in range(n+1)]
    for _ in range(n-1):
        u = int(input[ptr])
        v = int(input[ptr+1])
        adj[u].append(v)
        adj[v].append(u)
        ptr += 2
    
    # Precompute distances using BFS for each node
    dist = [ [0]*(n+1) for _ in range(n+1) ]
    for u in range(1, n+1):
        visited = [False]*(n+1)
        q = deque()
        q.append(u)
        visited[u] = True
        d = 0
        while q:
            level_size = len(q)
            for _ in range(level_size):
                v = q.popleft()
                for neighbor in adj[v]:
                    if not visited[neighbor]:
                        visited[neighbor] = True
                        d += 1
                        q.append(neighbor)
                        dist[u][neighbor] = d
        # The above code sets dist[u][v] for all v reachable from u
    
    total = 0
    for l in range(1, n+1):
        for r in range(l, n+1):
            max_dist = 0
            for u in range(l, r+1):
                for v in range(u, r+1):
                    if dist[u][v] > max_dist:
                        max_dist = dist[u][v]
            total += max_dist
    
    print(total)

if __name__ == "__main__":
    main()
```

### Explanation
- **Tree Representation**: The tree is read from the input and stored as an adjacency list, which allows efficient traversal.
- **BFS for Distance Calculation**: For each node, BFS is used to compute the shortest path to all other nodes. This ensures that we have the shortest distance between any two nodes in the tree.
- **Interval Diameter Calculation**: For each interval `[l, r]`, we check all pairs of nodes within the interval to find the maximum distance, which is the diameter of that interval. The sum of these diameters for all intervals gives the final result.

This approach ensures that we accurately compute the sum of diameters for all intervals while efficiently handling the tree structure and BFS traversal.