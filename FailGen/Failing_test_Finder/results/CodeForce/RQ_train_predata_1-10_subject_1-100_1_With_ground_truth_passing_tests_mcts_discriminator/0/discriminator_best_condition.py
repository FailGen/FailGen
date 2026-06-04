To solve this problem, we need to determine the minimum value of the difference between the maximum and minimum sums of the weights of edges traversed by a path from vertex 1 to vertex n in a connected graph. The graph's edges are colored, and each color contributes to a sum that needs to be balanced.

### Approach
The approach to solve this problem involves using a modified Dijkstra's algorithm to explore paths from vertex 1 to vertex n. The key idea is to track the sums of edge weights for each color (red, green, blue) as we traverse the graph. We use a priority queue to explore paths in order of the current minimal difference between the maximum and minimum sums of the edge weights. This ensures that we find the path with the smallest possible difference between the maximum and minimum sums of the three colors.

### Solution Code
```python
import heapq

def rgb_walking(test_cases: list) -> list:
    results = []
    for case in test_cases:
        n, m, x, edges, colors = case
        adj = [[] for _ in range(n + 1)]
        for u, v, w, c in edges:
            adj[u].append((v, w, c))
            adj[v].append((u, w, c))
        
        heap = []
        visited_key = {}
        initial_sr, initial_sg, initial_sb = 0, 0, 0
        initial_diff = max(initial_sr, initial_sg, initial_sb) - min(initial_sr, initial_sg, initial_sb)
        heapq.heappush(heap, (initial_diff, 0, 1, initial_sr, initial_sg, initial_sb))
        visited = {}
        visited_key = {}
        
        for i in range(n + 1):
            visited_key[i] = {}
            visited[i] = {}
        
        found = False
        while heap:
            current_diff, sr, v, w_r, w_g, w_b = heapq.heappop(heap)
            if v == n:
                if not found:
                    results.append(current_diff)
                    found = True
                break
            if current_diff > visited_key[v].get((w_r, w_g, w_b), float('inf')):
                continue
            for (u, weight, c) in adj[v]:
                new_sr = sr
                new_sg = sg
                new_sb = sb
                if c == 'r':
                    new_sr = sr + weight
                elif c == 'g':
                    new_sg = sg + weight
                elif c == 'b':
                    new_sb = sb + weight
                
                key = (v, new_sr, new_sg, new_sb)
                if key in visited:
                    if visited[key] <= current_diff:
                        continue
                visited[key] = current_diff
                
                new_diff = max(new_sr, new_sg, new_sb) - min(new_sr, new_sg, new_sb)
                heapq.heappush(heap, (new_diff, new_sr, u, new_sr, new_sg, new_sb))
        
        results.append(current_diff if found else 0)
    return results

results = []
for case in test_cases:
    n, m, x = case[0], case[1], case[2]
    edges = case[3]
    colors = case[4]
    
    # Build adjacency list
    adj = [[] for _ in range(n + 1)]
    for u, v, w, c in edges:
        adj[u].append((v, w, c))
        adj[v].append((u, w, c))
    
    heap = []
    initial_sr, initial_sg, initial_sb = 0, 0, 0
    initial_diff = max(initial_sr, initial_sg, initial_sb) - min(initial_sr, initial_sg, initial_sb)
    heapq.heappush(heap, (initial_diff, 0, 1, initial_sr, initial_sg, initial_sb))
    
    # Dictionary to keep track of visited states and their minimal difference
    visited = {}
    for i in range(n + 1):
        visited[i] = {}
    
    found = False
    while heap:
        current_diff, sr, v, w_r, w_g, w_b = heapq.heappop(heap)
        if v == n:
            if not found:
                results.append(current_diff)
                found = True
            break
        if (sr, w_r, w_g, w_b) in visited[v]:
            if visited[v][(sr, w_r, w_g, w_b)] <= current_diff:
                continue
        visited[v][(sr, w_r, w_g, w_b)] = current_diff
        
        for (u, weight, c) in adj[v]:
            new_sr, new_sg, new_sb = sr, w_g, w_b
            if c == 'r':
                new_sr += weight
            elif c == 'g':
                new_sg += weight
            else:
                new_sb += weight
            
            key = (v, new_sr, new_sg, new_sb)
            if key in visited[v]:
                if visited[v][key] <= current_diff:
                    continue
            
            new_diff = max(new_sr, new_sg, new_sb) - min(new_sr, new_sg, new_sb)
            heapq.heappush(heap, (new_diff, new_sr, u, new_sr, new_sg, new_sb))
    
    results.append(current_diff if found else 0)
```

### Explanation
1. **Graph Representation**: The graph is represented using an adjacency list where each node points to its neighbors along with the edge's weight and color.
2. **Priority Queue**: A priority queue (min-heap) is used to explore paths, prioritizing those with the smallest current difference between the maximum and minimum sums of the edge weights.
3. **State Tracking**: Each state in the priority queue includes the current difference, sums of each color, and the current node. This ensures that we track the minimal difference for each state.
4. **Visited States**: A dictionary is used to keep track of the minimal difference for each state to avoid revisiting paths with higher differences.
5. **Termination**: The algorithm terminates when a path reaches the destination node (vertex n), ensuring the minimal difference is found.

This approach efficiently balances the sums of edge weights for each color, ensuring the minimal possible difference between the maximum and minimum sums is found.