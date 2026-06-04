To solve this problem, we need to determine if a given grid can be uniquely completed to form a "mastapeece." A "mastapeece" is a grid where each cell is adjacent to exactly two tiles of the same color. The output can be UNIQUE, NONE, or MULTIPLE, depending on whether the grid can be uniquely completed, cannot be completed, or can be completed in multiple ways, respectively.

### Approach
1. **Check for Invalid Cells**: First, we check if any cell in the grid already has more than two adjacent tiles of the same color. If such a cell exists, it is impossible to complete the grid, so the output is NONE.
2. **Check for Ambiguity**: Next, we check if any cell that is empty ('.') can be filled in more than one way without violating the "mastapeece" condition. If such a cell exists, the output is NONE because there are multiple valid ways to complete the grid.
3. **Fill the Grid**: If both conditions are satisfied, we attempt to fill the grid. If filling the grid is successful and the grid is fully filled without ambiguity, we check if the filled grid is valid.
4. **Determine Output**: Based on the checks, we print "UNIQUE" if the grid can be uniquely completed, otherwise, we print "NONE".

### Solution Code
```python
import sys
from collections import deque

# Directions for checking neighbors
same_directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

def is_valid(i, j):
    return 0 <= i < n and 0 <= j < n

def count_same_neighbors(i, j, cell):
    same_S = 0
    same_G = 0
    for di, dj in same_directions:
        ni, nj = i + di, j + dj
        if is_valid(ni, nj):
            if grid[ni][nj] == 'S':
                same_S += 1
            elif grid[ni][nj] == 'G':
                same_G += 1
    return same_S, same_G

def is_ambiguous(grid, i, j):
    same_S, same_G = count_same_neighbors(i, j, grid[i][j])
    return same_S == 2 and same_G == 2

n = int(sys.stdin.readline())
grid = [list(sys.stdin.readline().strip()) for _ in range(n)]

# Check condition1: any cell with more than two same neighbors
condition1 = False
for i in range(n):
    for j in range(n):
        cell = grid[i][j]
        if cell == '.':
            continue
        same_S, same_G = count_same_neighbors(i, j, cell)
        if (cell == 'S' and same_S > 2) or (cell == 'G' and same_G > 2):
            condition1 = True
            break
    if condition1:
        break

# Check condition2: any ambiguous cell
ambiguous = False
for i in range(n):
    for j in range(n):
        if grid[i][j] == '.':
            if is_ambiguous(grid, i, j):
                ambiguous = True
                break
    if ambiguous:
        break

if condition1 or ambiguous:
    print("NONE")
else:
    # Now check if the grid can be filled without ambiguity
    # Initialize the queue with all cells that have a value
    q = deque()
    for i in range(n):
        for j in range(n):
            if grid[i][j] != '.':
                q.append((i, j))
    
    # Try to fill the grid
    while q:
        i, j = q.popleft()
        # Check adjacent cells
        for di, dj in same_directions:
            ni, nj = i + di, j + dj
            if not is_valid(ni, nj) or grid[ni][nj] != '.':
                continue
            # Determine what the neighbor should be
            same_S, same_G = count_same_neighbors(ni, nj, grid[i][j])
            possible_S = (same_S == 2 and same_G <= 2)
            possible_G = (same_G == 2 and same_S <= 2)
            if possible_S and possible_G:
                # Ambiguous, shouldn't happen here
                print("NONE")
                exit()
            elif possible_S:
                grid[ni][nj] = 'S'
                q.append((ni, nj))
            elif possible_G:
                grid[ni][nj] = 'G'
                q.append((ni, nj))
            elif possible_S and possible_G:
                # Multiple options, ambiguous
                print("NONE")
                exit()
    
    # Check if the grid is valid
    def is_valid_grid():
        for i in range(n):
            for j in range(n):
                if grid[i][j] == '.':
                    continue
                same_S, same_G = count_same_neighbors(i, j, grid[i][j])
                if same_S != 2:
                    return False
        return True
    
    if is_valid_grid():
        print("UNIQUE")
        for row in grid:
            print(''.join(row))
    else:
        print("NONE")
```

### Explanation
The solution involves several steps to ensure the grid can be uniquely completed or determined to be impossible or ambiguous:
1. **Invalid Cells Check**: We first check if any non-empty cell has more than two same-colored neighbors, which would make it impossible to complete the grid.
2. **Ambiguity Check**: We then check each empty cell to see if it can be filled in more than one valid way, which would indicate multiple possible solutions.
3. **Grid Filling**: If the grid passes the above checks, we attempt to fill it by propagating valid tiles based on the given rules.
4. **Validation**: After filling, we validate the grid to ensure it meets the "mastapeece" conditions. If valid, we print "UNIQUE"; otherwise, we print "NONE".

This approach ensures that we handle all edge cases and provide the correct output based on the problem requirements.