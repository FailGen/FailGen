To determine the correctness of the output, we can use the following conditions:

**Correct Conditions:**
1. The output must be "UNIQUE".
2. The grid must be completely filled (no '.' cells remain).

**Incorrect Conditions:**
1. The output is "NONE" or "UNIQUE" but the grid is not completely filled.
2. The output is "NONE" and the grid cannot be filled in any way to meet the conditions.

These conditions ensure that we accurately distinguish between correct and incorrect outputs based on the grid's state after processing.

```python
# Conditions to determine correctness of the output
# Correct output is "UNIQUE" and grid is fully filled
conditions = [
    (output == "UNIQUE") and (all(cell != '.' for row in grid for cell in row)),
    # Additional incorrect cases
    (output != "UNIQUE") or (any(cell == '.' for row in grid for cell in row)),
]

# Function to check each condition
def is_correct(grid, output):
    if output == "UNIQUE":
        return all(cell != '.' for row in grid for cell in row)
    else:
        return False

# Main function to determine output based on conditions
def solve():
    n = int(sys.stdin.readline())
    grid = [list(sys.stdin.readline().strip()) for _ in range(n)]
    
    # Check if the grid is already invalid
    def is_valid_grid():
        for i in range(n):
            for j in range(n):
                if grid[i][j] == '.':
                    continue
                same = 0
                for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    ni, nj = i + di, j + dj
                    if is_valid(ni, nj) and grid[ni][nj] == grid[i][j]:
                        same += 1
                if same != 2:
                    return False
        return True
    
    # Try to fill the grid
    def fill_grid():
        q = deque()
        for i in range(n):
            for j in range(n):
                if grid[i][j] != '.':
                    q.append((i, j))
        
        while q:
            i, j = q.popleft()
            # Check adjacent cells
            for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                ni, nj = i + di, j + dj
                if 0 <= ni < n and 0 <= nj < n and grid[ni][nj] != '.':
                    # Determine possible neighbors
                    same_S = 0
                    same_G = 0
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        x, y = ni + dx, nj + dy
                        if is_valid(x, y) and grid[x][y] == 'S':
                            same_S += 1
                        elif is_valid(x, y) and grid[x][y] == 'G':
                            same_G += 1
                    # Decide on the cell value
                    possible = False
                    if same_S == 2 and same_G <= 2:
                        grid[ni][nj] = 'S'
                        possible = True
                    elif same_G == 2 and same_S <= 2:
                        grid[ni][nj] = 'G'
                        possible = True
                    if possible:
                        q.append((ni, nj))
                    else:
                        return False
                else:
                    continue
                if possible:
                    break
            else:
                continue
            break
        return True
    
    # Check if the initial grid is valid
    if not is_valid_grid():
        print("NONE")
        return
    
    # Try to fill the grid
    if not fill_grid():
        print("NONE")
        return
    
    # Check if filled grid is valid
    if not is_valid_grid():
        print("NONE")
        return
    
    # Check if the grid is filled completely
    if all(cell != '.' for row in grid for cell in row):
        print("UNIQUE")
        for row in grid:
            print(''.join(row))
    else:
        print("NONE")
```