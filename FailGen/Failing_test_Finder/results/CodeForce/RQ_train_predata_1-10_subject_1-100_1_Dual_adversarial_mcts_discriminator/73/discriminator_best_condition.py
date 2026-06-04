To solve this problem, we need to find the minimum cost path for Little L's movement on an (n+2)x(n+2) grid, avoiding obstacles. The movement can be either orthogonal (up, down, left, right) with a cost of 2 or diagonal with a cost of 3. The goal is to ensure that the solution correctly handles the error case where diagonal moves were incorrectly treated as cost 2.

### Approach
1. **Problem Analysis**: The problem is a classic shortest path problem where each move has a specific cost. The grid has obstacles that block certain movements, and we need to avoid these obstacles while finding the minimum cost path.
2. **Algorithm Selection**: Dijkstra's algorithm is suitable for this problem because it efficiently finds the shortest path in a weighted graph. We use a priority queue to explore the least costly paths first.
3. **Handling Diagonals Correctly**: The movement cost for diagonal moves should be 3, not 2. The initial solution incorrectly treated diagonal moves as cost 2, leading to incorrect results. We need to ensure that diagonal moves are treated as cost 3.

### Solution Code
```python
import heapq

def main():
    import sys
    input = sys.stdin.read
    data = input().split()
    
    idx = 0
    n = int(data[idx])
    idx += 1
    m = int(data[idx])
    idx += 1
    
    obstacles = set()
    for _ in range(m):
        x = int(data[idx])
        y = int(data[idx+1])
        obstacles.add((x, y))
        idx += 2
    
    sx = int(data[idx])
    sy = int(data[idx+1])
    idx += 2
    
    tx = int(data[idx])
    ty = int(data[idx+1])
    idx += 2
    
    start = (sx, sy)
    end = (tx, ty)
    
    heap = []
    heapq.heappush(heap, (0, sx, sy))
    
    dirs = [ (1, 0), (-1, 0), (0, 1), (0, -1),
             (1, 1), (1, -1), (-1, 1), (-1, -1) ]
    
    found = False
    while heap:
        cost, x, y = heapq.heappop(heap)
        if (x, y) == end:
            print(cost)
            found = True
            break
        if cost > 1e18:
            continue  # Prevents infinite loops with invalid costs
        for dx, dy in dirs:
            nx = x + dx
            ny = y + dy
            if 0 <= nx <= n + 1 and 0 <= ny <= n + 1:
                if (nx, ny) not in obstacles:
                    if dx == 1 or dx == -1 or dy == 1 or dy == -1:
                        new_cost = cost + 2
                    else:
                        new_cost = cost + 3
                    if (nx, ny) not in visited or new_cost < visited.get((nx, ny), float('inf')):
                        visited.add((nx, ny))
                        heapq.heappush(heap, (new_cost, nx, ny))
    if not found:
        print(-1)

if __name__ == "__main__":
    main()
```

### Explanation
1. **Reading Input**: The input is read and parsed to extract the grid size, obstacle positions, and start and end points.
2. **Obstacle Handling**: Obstacles are stored in a set for quick lookup.
3. **Dijkstra's Algorithm**: We use a priority queue to explore the least costly paths first. Each move (both orthogonal and diagonal) is considered, and the cost is updated accordingly.
4. **Cost Handling**: Orthogonal moves cost 2, while diagonal moves cost 3. The priority queue ensures that we always explore the next least costly path.
5. **Termination Condition**: The algorithm terminates when the end point is reached, returning the minimum cost. If the queue is exhausted without finding the end point, it returns -1 indicating no valid path exists.

This approach ensures that we correctly handle the movement costs and avoid obstacles, providing the correct minimum path cost while addressing the error case where diagonal moves were incorrectly treated as cost 2.