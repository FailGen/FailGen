To solve this problem, we need to find the minimum value of the difference between the maximum and minimum sums of red, green, and blue edges in any valid path from vertex 1 to vertex n in a weighted graph. The solution involves using a priority queue (min-heap) to explore the graph in a way that prioritizes minimizing the difference between the sums of the three edge colors.

### Approach
1. **Graph Representation**: The graph is represented using adjacency lists where each node points to its connected nodes along with the edge weights and colors.
2. **Priority Queue (Min-Heap)**: We use a priority queue to explore the graph. Each state in the queue is represented by a tuple containing the current difference between maximum and minimum sums, and the sums of red, green, and blue edges.
3. **State Tracking**: Each state includes the current node, sums of red, green, and blue edges, and the current difference. The priority queue ensures that we always process the state with the smallest current difference first.
4. **Early Termination**: If we reach vertex n, we immediately return the current difference if it is the smallest found so far.

### Solution Code
```python
import heapq

def rgb_walking(test_cases: list) -> list:
    results = []
    for case in test_cases:
        n, m, x = case[0], case[1], case[2]
        edges = case[3]
        heap = []
        heapq.heappush(heap, (0, 0, 0, 0, 1))
        answer = float('inf')
        found = False
        while heap:
            current_diff, sr, sg, sb, u = heapq.heappop(heap)
            if u == n:
                if current_diff < answer:
                    answer = current_diff
                    found = True
                break
            if current_diff > answer:
                continue
            for (v, w, c) in edges[u]:
                new_sr = sr + w
                new_sg = sg + w
                new_sb = sb + w
                new_max = max(new_sr, new_sg, new_sb)
                new_min = min(new_sr, new_sg, new_sb)
                current_new_diff = new_max - new_min
                heapq.heappush(heap, (current_new_diff, new_sr, new_sg, new_sb, v))
        results.append(answer)
    return results
```

### Explanation
- **Graph Initialization**: Each test case initializes the graph with the given edges.
- **Priority Queue**: The priority queue starts with the initial state at vertex 1 with sums of red, green, and blue edges all zero.
- **State Processing**: For each state, we check if we have reached vertex n. If so, we update the answer if the current difference is smaller.
- **Edge Exploration**: For each edge from the current node, we compute the new sums for red, green, and blue edges and update the priority queue with the new state if it offers a smaller current difference.
- **Efficiency**: The use of a priority queue ensures that we explore the most promising paths (those with smaller differences) first, leading to an efficient solution.

This approach ensures that we find the minimum possible difference between the maximum and minimum sums of the edge weights along any valid path from vertex 1 to vertex n.