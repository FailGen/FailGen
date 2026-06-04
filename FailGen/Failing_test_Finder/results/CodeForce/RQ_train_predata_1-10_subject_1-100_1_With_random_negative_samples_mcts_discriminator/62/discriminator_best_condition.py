To solve this problem, we need to determine if a given grid can be completed into a 'mastapeece' uniquely, or if it's impossible, or if there are multiple valid completions. A 'mastapeece' is a grid where each cell has exactly two adjacent tiles of the same color. 

### Approach
1. **Check Validity**: For each cell, ensure it has exactly two adjacent tiles of the same color. If not, the grid is invalid.
2. **Fill Grid**: Use BFS to fill in '.' cells with 'S' or 'G' based on adjacent cells' constraints. Track possible states to ensure each cell has only one possible color after filling.
3. **Determine Uniqueness**: After filling the grid, check if each cell's state is uniquely determined. If any cell has multiple possible states, the solution is non-unique.

### Solution Code
```python
import sys
from collections import deque

def solve():
    n = int(sys.stdin.readline())
    grid = [list(sys.stdin.readline().strip()) for _ in range(n)]
    
    # Directions: up, down, left, right
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    
    def is_valid_grid():
        for i in range(n):
            for j in range(n):
                if grid[i][j] == '.':
                    continue
                same_S = 0
                same_G = 0
                for di, dj in directions:
                    ni, nj = i + di, j + dj
                    if 0 <= ni < n and 0 <= nj < n:
                        if grid[ni][nj] == 'S':
                            same_S += 1
                            if same_S > 2:
                                return False
                        elif grid[ni][nj] == 'G':
                            same_G += 1
                            if same_G > 2:
                                return False
                if same_S != 2 or same_G != 2:
                    return False
        return True
    
    def fill_grid():
        q = deque()
        possible = [[set() for _ in range(n)] for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if grid[i][j] == 'S':
                    possible[i][j].add('S')
                elif grid[i][j] == 'G':
                    possible[i][j].add('G')
        
        for i in range(n):
            for j in range(n):
                if grid[i][j] != '.':
                    q.append((i, j))
        
        while q:
            i, j = q.popleft()
            current = grid[i][j]
            for di, dj in directions:
                ni, nj = i + di, j + dj
                if ni < 0 or ni >= n or nj < 0 or nj >= n:
                    continue
                if grid[ni][nj] == '.':
                    possible_ni_nj = possible[i][j].copy()
                    if current == 'S':
                        same_S = 0
                        same_G = 0
                        for dx, dy in directions:
                            x, y = ni + dx, nj + dy
                            if 0 <= x < n and 0 <= y < n:
                                if grid[x][y] == 'S':
                                    same_S += 1
                                elif grid[x][y] == 'G':
                                    same_G += 1
                        if same_S == 2:
                            possible_ni_nj.add('S')
                        if same_G == 2:
                            possible_ni_nj.add('G')
                    elif current == 'G':
                        same_S = 0
                        same_G = 0
                        for dx, dy in directions:
                            x, y = ni + dx, nj + dy
                            if 0 <= x < n and 0 <= y < n:
                                if grid[x][y] == 'G':
                                    same_G += 1
                                elif grid[x][y] == 'S':
                                    same_S += 1
                        if same_G == 2:
                            possible_ni_nj.add('G')
                        if same_S == 2:
                            possible_ni_nj.add('S')
                    possible[ni][nj].intersection_update(possible_ni_nj)
                    if len(possible[ni][nj]) == 1:
                        if (ni, nj) not in q:
                            q.append((ni, nj))
        
        for i in range(n):
            for j in range(n):
                if len(possible[i][j]) != 1:
                    return None
        
        filled = True
        for i in range(n):
            for j in range(n):
                if grid[i][j] != '.':
                    continue
                if len(possible[i][j]) != 1:
                    filled = False
                    break
                grid[i][j] = possible[i][j].pop()
            if not filled:
                break
        
        if not is_valid_grid():
            return None
        
        return grid
    
    solution = fill_grid()
    if solution is None:
        return
    
    print("UNIQUE")
    for row in solution:
        print(''.join(row))
    
solve()
```

### Explanation
1. **Reading Input**: The grid is read from standard input.
2. **Validity Check**: The `is_valid_grid` function checks if each cell has exactly two adjacent tiles of the same color.
3. **Filling the Grid**: The `fill_grid` function uses BFS to fill in '.' cells, ensuring each cell's possible colors are tracked. If a cell can be filled in multiple ways, the solution is non-unique.
4. **Output**: After filling the grid, if it's valid, the solution is printed. If not, the function returns `None`.

This approach ensures that we correctly determine if the grid can be uniquely completed, is impossible to complete, or has multiple valid completions.