To solve this problem, we need to determine the minimum cost for Little L to travel from a starting point to an ending point in a maze with obstacles. The maze allows movement in both orthogonal (costing 2 units) and diagonal (costing 3 units) directions. The solution must efficiently find the shortest path using Dijkstra's algorithm, which is suitable for weighted graphs.

### Approach
1. **Problem Analysis**: The maze is represented as an (n+2)x(n+2) grid with obstacles. The movement can be either orthogonal or diagonal, each with different costs. The goal is to find the minimum cost path from the start to the end point, avoiding obstacles.

2. **Intuition**: Dijkstra's algorithm is ideal for this problem as it efficiently finds the shortest path in a weighted graph. The algorithm uses a priority queue to explore nodes starting from the initial point, always expanding the least costly node first.

3. **Algorithm Selection**: We use Dijkstra's algorithm with a priority queue to explore each node's neighbors, updating the minimum cost to reach each node. The algorithm terminates when the end node is reached, returning the accumulated cost.

4. **Complexity Analysis**: The algorithm efficiently handles the problem by exploring each node once and processing each edge in constant time, making it suitable for the given constraints.

### Solution Code
```python
import heapq

def main():
    import sys
    input = sys.stdin.read().split()
    ptr = 0
    n = int(input[ptr])
    ptr += 1
    m = int(input[ptr])
    ptr += 1
    obstacles = set()
    for _ in range(m):
        x = int(input[ptr])
        y = int(input[ptr+1])
        obstacles.add((x, y))
        ptr += 2
    start = (int(input[ptr]), int(input[ptr+1]))
    ptr += 2
    end = (int(input[ptr]), int(input[ptr+1]))
    ptr += 2

    dirs = [ (1, 0), (-1, 0), (0, 1), (0, -1),
              (1, 1), (1, -1), (-1, 1), (-1, -1) ]

    heap = []
    heapq.heappush(heap, (0, start[0], start[1]))
    visited = {}

    found = False
    while heap:
        cost, x, y = heapq.heappop(heap)
        if (x, y) == end:
            print(cost)
            found = True
            break
        if (x, y) in visited:
            if cost > visited[(x, y)]:
                continue
        visited[(x, y)] = cost
        for dx, dy in dirs:
            nx = x + dx
            ny = y + dy
            if 0 <= nx <= n + 1 and 0 <= ny <= n + 1:
                if (nx, ny) not in obstacles:
                    new_cost = cost + (2 if (dx == 0 or dy == 0) else 3)
                    if (nx, ny) not in visited or new_cost < visited.get((nx, ny), float('inf')):
                        visited[(nx, ny)] = new_cost
                        heapq.heappush(heap, (new_cost, nx, ny))
    if not found:
        print(-1)

if __name__ == "__main__":
    main()
```

### Explanation
1. **Reading Input**: The input is read and parsed into the grid size, number of obstacles, obstacle coordinates, and the start and end points.

2. **Priority Queue Initialization**: A priority queue (min-heap) is used to explore nodes starting from the initial point (start). Each node is represented by its coordinates and the cost to reach it.

3. **Exploring Neighboring Nodes**: For each node, we explore all possible orthogonal and diagonal moves. Each move's new cost is calculated, and if it's the first time reaching that node or a cheaper path is found, the node is added to the priority queue.

4. **Termination Condition**: The algorithm terminates when the end node is reached, printing the accumulated cost. If the queue is exhausted without reaching the end, -1 is printed indicating the end is unreachable.

This approach ensures that we find the shortest path efficiently using Dijkstra's algorithm, handling both orthogonal and diagonal movements with their respective costs.