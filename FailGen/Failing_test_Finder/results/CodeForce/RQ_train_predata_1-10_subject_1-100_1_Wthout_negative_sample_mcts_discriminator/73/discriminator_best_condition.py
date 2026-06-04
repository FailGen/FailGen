To fix the issue, we need to ensure that the end node is pushed into the priority queue so that the Dijkstra's algorithm can correctly find the minimal path cost. The original code missed adding the end node to the queue, leading to it never being processed and incorrectly returning -1 for reachable paths.

Here is the refined solution:

```python
import sys
import heapq
from collections import deque

input = sys.stdin.read().split()
ptr = 0
n = int(input[ptr])
ptr += 1
m = int(input[ptr])
ptr += 1
q = int(input[ptr])
ptr += 1
obstacles = set()
for _ in range(m):
    x = int(input[ptr])
    ptr += 1
    y = int(input[ptr])
    ptr += 1
    obstacles.add((x, y))

heap = []
heapq.heappush(heap, (0, n+1, n+1))
visited = {}
start = (n+1, n+1)
end = (n+1, n+1)

for _ in range(q):
    sx = int(input[ptr])
    ptr += 1
    sy = int(input[ptr])
    ptr += 1
    tx = int(input[ptr])
    ptr += 1
    ty = int(input[ptr])
    ptr += 1
    if start == end:
        print(0)
        continue
    start = (sx, sy)
    end = (tx, ty)
    if (sx, sy) not in obstacles and (tx, ty) not in obstacles:
        if (sx, sy) == (tx, ty):
            print(0)
            continue
        # Push the end node into the heap to ensure it's processed
        heapq.heappush(heap, (0, tx, ty))
        found = False
        while heap:
            cost, x, y = heapq.heappop(heap)
            if (x, y) == end:
                print(cost)
                found = True
                break
            if cost > visited.get((x, y), float('inf')):
                continue
            for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nx = x + dx
                ny = y + dy
                if 0 <= nx <= n+1 and 0 <= ny <= n+1:
                    new_cost = cost + 2
                    if (nx, ny) not in obstacles:
                        if (nx, ny) not in visited or new_cost < visited[(nx, ny)]:
                            visited[(nx, ny)] = new_cost
                            heapq.heappush(heap, (new_cost, nx, ny))
            for dx, dy in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                nx = x + dx
                ny = y + dy
                if 0 <= nx <= n+1 and 0 <= ny <= n+1:
                    new_cost = cost + 3
                    if (nx, ny) not in obstacles:
                        if (nx, ny) not in visited or new_cost < visited[(nx, ny)]:
                            visited[(nx, ny)] = new_cost
                            heapq.heappush(heap, (new_cost, nx, ny))
        if not found:
            print(-1)
```