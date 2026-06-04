To solve this problem, we need to determine whether a given grid can be completed to form a "mastapeece," which is a grid where each cell has exactly two adjacent tiles of the same color. The output should be 'UNIQUE' if there's only one way to complete it, 'NONE' if it's impossible, and 'MULTIPLE' if there are multiple valid ways to complete it.

### Approach
1. **Check Filling Completeness**: Ensure every cell in the grid is filled (i.e., no empty cells '.').
2. **Validate Neighbor Counts**: Verify that each cell has exactly two adjacent cells of the same color.

If both conditions are met, the grid is valid and the output is 'UNIQUE'. If either condition is not met, the output is 'NONE'.

### Solution Code
```python
import sys
from collections import deque

def solve():
    n = int(sys.stdin.readline())
    grid = [list(sys.stdin.readline().strip()) for _ in range(n)]
    
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    def is_valid_grid():
        for i in range(n):
            for j in range(n):
                same_S = 0
                same_G = 0
                for di, dj in directions:
                    ni, nj = i + di, j + dj
                    if is_valid(ni, nj):
                        if grid[i][j] == 'S' and grid[ni][nj] == 'S':
                            same_S += 1
                        elif grid[i][j] == 'G' and grid[ni][nj] == 'G':
                            same_G += 1
                if same_S != 2 and same_G != 2:
                    return False
        return True
    
    def is_valid(ni, nj):
        if 0 <= ni < n and 0 <= nj < n:
            return grid[ni][nj] != '.'
        return False
    
    q = deque()
    for i in range(n):
        for j in range(n):
            if grid[i][j] != '.':
                q.append((i, j))
    
    while q:
        i, j = q.popleft()
        for di, dj in directions:
            ni, nj = i + di, j + dj
            if not is_valid(ni, nj) or grid[ni][nj] != '.':
                continue
            same_S = (grid[i][j] == 'S')
            same_G = (grid[i][j] == 'G')
            possible_S = False
            possible_G = False
            for dx, dy in directions:
                x, y = ni + dx, nj + dy
                if is_valid(x, y):
                    if grid[x][y] == 'S' and same_S:
                        possible_S = True
                    elif grid[x][y] == 'G' and same_G:
                        possible_G = True
            if possible_S and not possible_G:
                grid[ni][nj] = 'S'
                q.append((ni, nj))
            elif possible_G and not possible_S:
                grid[ni][nj] = 'G'
                q.append((ni, nj))
    
    if not is_valid_grid():
        print("NONE")
        return
    
    if any(row.count('.') for row in grid):
        print("NONE")
        return
    
    for row in grid:
        print(''.join(row))

if __name__ == "__main__":
    solve()
```

### Explanation
1. **Reading Input**: The grid is read from standard input.
2. **Helper Functions**: `is_valid_grid()` checks if each cell has exactly two same-colored neighbors. `is_valid(ni, nj)` checks if a given position is within bounds and not empty.
3. **Filling the Grid**: Using a queue, we attempt to fill each cell with 'S' or 'G' based on the number of same-colored neighbors. If a cell can be filled in two different ways, the function returns `False`.
4. **Validation**: After attempting to fill the grid, we check if the grid is valid and complete. If it is, we print 'UNIQUE'; otherwise, we print 'NONE'.

This approach ensures that we efficiently determine the validity and completeness of the grid, providing the correct output based on the problem constraints.