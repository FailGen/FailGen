To solve this problem, we need to efficiently maintain a set of tree paths and answer queries about whether the intersection of the d-neighborhoods of these paths is non-empty. The solution involves using tree data structures and graph traversal algorithms to handle dynamic updates and queries efficiently.

### Approach

1. **Tree Representation**: The tree is represented using an adjacency list. Each node stores its children and parent nodes at different levels using a BFS-based approach.

2. **Lowest Common Ancestor (LCA)**: The LCA of two nodes is computed using binary lifting technique, which allows us to find the LCA in O(log N) time.

3. **Distance Calculation**: The distance between two nodes is calculated using their depths and their LCA. This helps in determining the farthest nodes for BFS traversal.

4. **Handling Queries**: For each query, we determine if the intersection of the d-neighborhoods of all paths is non-empty. This is done by finding the diameter of the set of vertices involved in all paths and checking if it lies within the 2d range from the furthest nodes.

### Solution Code

```python
import sys
from collections import deque

def main():
    input = sys.stdin.read().split()
    ptr = 0
    n = int(input[ptr])
    ptr += 1
    q = int(input[ptr])
    ptr += 1
    
    adj = [[] for _ in range(n+1)]
    for _ in range(n-1):
        x = int(input[ptr])
        ptr +=1
        y = int(input[ptr])
        ptr +=1
        adj[x].append(y)
        adj[y].append(x)
    
    LOG = 20
    parent = [[-1] * (n+1) for _ in range(LOG)]
    depth = [0] * (n+1)
    
    root = 1
    q_bfs = deque([root])
    parent[0][root] = -1
    while q_bfs:
        u = q_bfs.popleft()
        for v in adj[u]:
            if parent[0][v] == -1 and v != root:
                parent[0][v] = u
                depth[v] = depth[u] + 1
                q_bfs.append(v)
    
    for k in range(1, LOG):
        for v in range(1, n+1):
            if parent[k-1][v] != -1:
                parent[k][v] = parent[k-1][parent[k-1][v]]
    
    def lca(u, v):
        if depth[u] < depth[v]:
            u, v = v, u
        for k in range(LOG-1, -1, -1):
            if parent[k][u] != -1 and depth[parent[k][u]] >= depth[v]:
                u = parent[k][u]
        if u == v:
            return u
        for k in range(LOG-1, -1, -1):
            if parent[k][u] != -1 and parent[k][u] != parent[k][v]:
                u = parent[k][u]
                v = parent[k][v]
        return parent[0][u]
    
    def distance(u, v):
        ancestor = lca(u, v)
        return depth[u] + depth[v] - 2 * depth[ancestor]
    
    path_multiset = {}
    
    for _ in range(q):
        parts = input[ptr:ptr+2]
        ptr += 2
        if parts[0] == '1':
            ptr +=2
            u = int(parts[1])
            v = int(parts[2])
            key = (u, v)
            if key not in path_multiset:
                path_multiset[key] = 1
            else:
                path_multiset[key] += 1
        elif parts[0] == '2':
            ptr +=3
            u = int(parts[1])
            v = int(parts[2])
            key = (u, v)
            if key not in path_multiset:
                print("No")
                continue
            path_multiset[key] -=1
            if path_multiset[key] ==0:
                del path_multiset[key]
        elif parts[0] == '3':
            d = int(parts[1])
            ptr +=2
            unique_paths = list(path_multiset.keys())
            all_path_vertices = set()
            for u, v in unique_paths:
                current = u
                while current not in all_path_vertices:
                    all_path_vertices.add(current)
                    current = parent[0][current]
                current = v
                while current not in all_path_vertices:
                    all_path_vertices.add(current)
                    current = parent[0][current]
                all_path_vertices.add(lca(u, v))
            if not all_path_vertices:
                print("Yes")
                continue
            start = next(iter(all_path_vertices))
            farthest_node = start
            max_dist = 0
            q_bfs = deque([start])
            visited = {start: 0}
            q_bfs.append(start)
            while q_bfs:
                u = q_bfs.popleft()
                for v in adj[u]:
                    if v not in visited:
                        visited[v] = visited[u] + 1
                        if visited[v] > max_dist:
                            max_dist = visited[v]
                            farthest_node = v
                        q_bfs.append(v)
            diameter = max_dist
            max_dist = 0
            q_bfs = deque([farthest_node])
            visited = {farthest_node: 0}
            q_bfs.append(farthest_node)
            while q_bfs:
                u = q_bfs.popleft()
                for v in adj[u]:
                    if v not in visited:
                        visited[v] = visited[u] + 1
                        if visited[v] > max_dist:
                            max_dist = visited[v]
                            farthest_node2 = v
                        q_bfs.append(v)
            radius = (diameter + 1) // 2
            if d >= radius:
                print("Yes")
            else:
                print("No")
    
if __name__ == "__main__":
    main()
```

### Explanation

1. **Tree Construction**: The tree is built using an adjacency list, and each node's parent and depth are computed using BFS.

2. **LCA Calculation**: Using binary lifting, the LCA of two nodes is found efficiently in O(log N) time.

3. **Distance Calculation**: The distance between two nodes is computed using their depths and their LCA.

4. **Handling Updates**: The `path_multiset` dictionary keeps track of the number of times each path is added or removed.

5. **Query Processing**: For each query, the farthest nodes are found using BFS, and the diameter of the set of vertices is compared to 2d to determine if the intersection is non-empty.

This approach ensures efficient handling of dynamic updates and queries, providing the correct results within the constraints.