To solve this problem, we need to determine if we can fill a given grid with black ('B') and white ('W') cells such that both colors form orthogonally connected regions. The solution must ensure that the grid can be filled in a way that both regions are connected, and if it's not possible, we should return "NO".

### Approach
1. **Initial Check**: Ensure that no two colored cells (B or W) are adjacent either by edge or corner. If any two colored cells are adjacent, it's impossible to form the required regions, so we return "NO".

2. **Filling the Grid**: If the initial check passes, we attempt to fill the grid in a checkerboard pattern. This means that each cell will be filled with 'B' or 'W' such that no two adjacent cells have the same color.

3. **Connectivity Check**: After filling the grid, we need to check if both 'B' and 'W' regions are connected. This is done by performing a BFS (Breadth-First Search) starting from the first occurrence of each color. If all cells of each color are reachable from their starting points, the regions are connected.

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
        n, m = int(input[ptr]), int(input[ptr + 1])
        ptr += 2
        grid = []
        for _ in range(n):
            grid.append(list(input[ptr]))
            ptr += 1
        
        # Step 1: Check for any two adjacent colored cells
        valid = True
        for i in range(n):
            for j in range(m):
                if grid[i][j] == '.':
                    continue
                # Check all 8 directions
                for di, dj in [(-1, -1), (-1, 0), (-1, 1),
                               (0, -1), (0, 1),
                               (1, -1), (1, 0), (1, 1)]:
                    ni, nj = i + di, j + dj
                    if 0 <= ni < n and 0 <= nj < m:
                        if grid[ni][nj] in ('B', 'W'):
                            valid = False
                            break
                if not valid:
                    break
            if not valid:
                break
        if not valid:
            print("NO")
            continue
        
        # Step 2: Fill the grid with a checkerboard pattern
        temp_grid = [row.copy() for row in grid]
        for i in range(n):
            for j in range(m):
                if temp_grid[i][j] == '.':
                    if (i + j) % 2 == 0:
                        temp_grid[i][j] = 'B'
                    else:
                        temp_grid[i][j] = 'W'
        
        # Step 3: Check connectivity of B and W regions
        B_connected = True
        W_connected = True
        
        # BFS for B
        start_i, start_j = -1, -1
        for i in range(n):
            for j in range(m):
                if temp_grid[i][j] == 'B':
                    start_i, start_j = i, j
                    break
            if start_i != -1:
                break
        if start_i == -1:
            B_connected = True  # No B cells, automatically connected
        else:
            visited = [[False for _ in range(m)] for __ in range(n)]
            q = deque()
            q.append((start_i, start_j))
            visited[start_i][start_j] = True
            found = False
            while q:
                i, j = q.popleft()
                for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    ni, nj = i + di, j + dj
                    if 0 <= ni < n and 0 <= nj < m:
                        if not visited[ni][nj] and temp_grid[ni][nj] == 'B':
                            visited[ni][nj] = True
                            q.append((ni, nj))
                            found = True
            if not found:
                B_connected = False
        
        # BFS for W
        start_i, start_j = -1, -1
        for i in range(n):
            for j in range(m):
                if temp_grid[i][j] == 'W':
                    start_i, start_j = i, j
                    break
            if start_i != -1:
                break
        if start_i == -1:
            W_connected = True  # No W cells, automatically connected
        else:
            visited = [[False for _ in range(m)] for __ in range(n)]
            q = deque()
            q.append((start_i, start_j))
            visited[start_i][start_j] = True
            found = False
            while q:
                i, j = q.popleft()
                for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    ni, nj = i + di, j + dj
                    if 0 <= ni < n and 0 <= nj < m:
                        if not visited[ni][nj] and temp_grid[ni][nj] == 'W':
                            visited[ni][nj] = True
                            q.append((ni, nj))
                            found = True
            if not found:
                W_connected = False
        
        if B_connected and W_connected:
            print("YES")
            for row in temp_grid:
                print(''.join(row))
        else:
            print("NO")

if __name__ == "__main__":
    solve()
```

### Explanation
The solution first checks if any two colored cells are adjacent, which would make it impossible to form the required regions. If this initial check passes, the grid is filled with a checkerboard pattern where each cell is filled with 'B' or 'W' such that no two adjacent cells have the same color. After filling, we use BFS to check if both 'B' and 'W' regions are connected. If both regions are connected, we print "YES" and the filled grid; otherwise, we print "NO".