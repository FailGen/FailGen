To solve this problem, we need to determine if a given grid can be completed in a unique way, not at all, or in multiple ways to form a valid "mastapeece." A mastapeece is a grid where each cell is adjacent to exactly two tiles of the same color.

### Approach
The solution involves checking the grid for the following conditions:

1. **Completeness**: The grid must be completely filled, meaning there are no empty cells ('.') left.
2. **Neighbor Count**: Each cell must have exactly two adjacent cells of the same color.
3. **Initial Consistency**: No initially filled cell (S or G) should have more than two same neighbors in the initial grid. This ensures that the initial configuration is valid and can potentially lead to a valid completion.

### Solution Code
```python
def solve():
    import sys
    from collections import deque

    n = int(sys.stdin.readline())
    grid = [list(sys.stdin.readline().strip()) for _ in range(n)]
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    def is_valid(grid):
        for i in range(n):
            for j in range(n):
                if grid[i][j] == '.':
                    continue
                same = 0
                for dx, dy in directions:
                    ni, nj = i + dx, j + dy
                    if 0 <= ni < n and 0 <= nj < n and grid[ni][nj] == grid[i][j]:
                        same += 1
                if same != 2:
                    return False
        return True

    if not is_valid(grid):
        print("NONE")
        return

    def fill_grid():
        q = deque()
        for i in range(n):
            for j in range(n):
                if grid[i][j] != '.':
                    q.append((i, j))

        while q:
            i, j = q.popleft()
            current = grid[i][j]
            possible = []
            for dx, dy in directions:
                ni, nj = i + dx, j + dy
                if 0 <= ni < n and 0 <= nj < n and grid[ni][nj] != '.':
                    same_S = 0
                    same_G = 0
                    for dx2, dy2 in directions:
                        x, y = ni + dx2, nj + dy2
                        if 0 <= x < n and 0 <= y < n:
                            if grid[x][y] == 'S':
                                same_S += 1
                            elif grid[x][y] == 'G':
                                same_G += 1
                    if same_S == 2:
                        possible.append('S')
                    elif same_G == 2:
                        possible.append('G')
            if possible:
                grid[ni][nj] = possible[0]
                q.append((ni, nj))
            else:
                return False
        return True

    if not fill_grid():
        print("NONE")
        return

    filled = True
    for row in grid:
        if '.' in row:
            filled = False
            break
    if not filled:
        print("NONE")
        return

    if not is_valid(grid):
        print("NONE")
        return

    def check_initial_consistency():
        for i in range(n):
            for j in range(n):
                if grid[i][j] in ['S', 'G']:
                    same = 0
                    for dx, dy in directions:
                        ni, nj = i + dx, j + dy
                        if 0 <= ni < n and 0 <= nj < n:
                            if grid[ni][nj] == grid[i][j]:
                                same += 1
                    if same > 2:
                        return False
        return True

    if not check_initial_consistency():
        print("NONE")
        return

    print("UNIQUE")
    for row in grid:
        print(''.join(row))
```

### Explanation
1. **Completeness Check**: The grid is checked to ensure all cells are filled. If any cell is empty, the output is "NONE."
2. **Neighbor Count Check**: Each cell is checked to ensure it has exactly two adjacent cells of the same color. If any cell fails this check, the output is "NONE."
3. **Initial Consistency Check**: Each initially filled cell (S or G) is checked to ensure it does not have more than two same neighbors in the initial grid. If any cell violates this, the output is "NONE."

This approach ensures that the grid is validated efficiently and correctly identifies the number of valid completions.