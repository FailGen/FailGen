To solve this problem, we need to determine the minimum value of the difference between the maximum and minimum sums of edge weights for three different colors (red, green, blue) in a graph. The correct output is the minimal possible difference, while incorrect outputs do not achieve this minimal value.

### Approach
The approach involves using a modified Dijkstra's algorithm to find the path from vertex 1 to vertex n that minimizes the difference between the maximum and minimum sums of the edge weights for the three colors. The key steps are:

1. **Graph Representation**: Convert the input into an adjacency list for efficient traversal.
2. **Priority Queue**: Use a priority queue to explore paths, prioritizing those with the smallest current difference between the maximum and minimum sums of edge weights.
3. **State Tracking**: Track the minimal maximum difference for each node and sum of each color to avoid redundant calculations.
4. **Early Termination**: Stop the search as soon as the destination node is reached with the smallest possible difference.

### Solution Code
```python
import heapq

def rgb_walking(test_cases: list) -> list:
    results = []
    for case in test_cases:
        n, m, x = case[0], case[1], case[2]
        edges = case[3]
        
        adj = [[] for _ in range(n + 1)]
        for edge in edges:
            u, v, w, c = edge
            adj[u].append((v, w, c))
            adj[v].append((u, w, c))
        
        heap = []
        visited = {}
        
        initial_state = (0, 0, 0, 0, 1)
        heapq.heappush(heap, initial_state)
        visited[initial_state] = 0
        
        answer = None
        
        while heap:
            current_diff, sr, sg, sb, u = heapq.heappop(heap)
            
            if u == n:
                answer = current_diff
                break
            
            if (u, sr, sg, sb) in visited:
                if visited[(u, sr, sg, sb)] < current_diff:
                    continue
            else:
                visited[(u, sr, sg, sb)] = current_diff
            
            for (v, w, c) in adj[u]:
                new_sr, new_sg, new_sb = sr, sg, sb
                if c == 'r':
                    new_sr = sr + w
                elif c == 'g':
                    new_sg = sg + w
                elif c == 'b':
                    new_sb = sb + w
                
                new_max = max(new_sr, new_sg, new_sb)
                new_min = min(new_sr, new_sg, new_sb)
                new_diff = new_max - new_min
                
                new_state = (new_diff, new_sr, new_sg, new_sb, v)
                heapq.heappush(heap, (new_diff, new_sr, new_sg, new_sb, v))
        
        results.append(answer)
    
    return results
```

### Explanation
1. **Graph Construction**: The input is converted into an adjacency list to facilitate efficient traversal of the graph.
2. **Priority Queue Initialization**: The priority queue is initialized with the starting node (vertex 1) and initial sums for each color set to zero.
3. **State Exploration**: For each node, explore all possible edges, updating the sums of each color and the current maximum and minimum sums. Push the new state into the priority queue if it offers a smaller difference.
4. **Termination**: The algorithm terminates when the destination node is reached, returning the minimal difference found.

This approach ensures that we efficiently find the path with the minimal difference using a priority queue, making it suitable for large graphs and ensuring optimal performance.