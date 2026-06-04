To solve this problem, we need to generate a 4x4 grid filled with unique integers from 1 to 16 and a sequence of moves for the user that appears correct but actually results in a score strictly less than half of the total sum of the grid. The solution should also include a grid that does not pass the sum check, making it invalid.

### Approach
1. **Grid Generation**: Generate a 4x4 grid with numbers 1 to 16 arranged in a specific order. This grid is correct but will be modified to include a duplicate, making it invalid.
2. **User Moves**: Generate a sequence of moves for the user that appears correct but results in a score less than half of the total sum. This involves ensuring the sum of the user's selected cells is less than half of the total sum of the grid.
3. **Validation Checks**: Ensure the generated grid and user moves pass basic validation checks (e.g., unique numbers, correct number of selections). However, the grid includes a duplicate, making it invalid despite passing the initial checks.

### Solution Code
```python
import random

def main():
    n = 4
    m = 4

    # Generate grid with a duplicate (e.g., two 16s)
    grid = [[i * m + j + 1 for j in range(m)] for i in range(n)]
    # Swap two random cells to create a duplicate
    i1, j1 = random.randint(0, n-1), random.randint(0, m-1)
    i2, j2 = random.randint(0, n-1), random.randint(0, m-1)
    while i1 == i2 and j1 == j2:
        i2, j2 = random.randint(0, n-1), random.randint(0, m-1)
    grid[i1][j1], grid[i2][j2] = grid[i2][j2], grid[i1][j1]

    # Calculate total sum of grid
    total_sum = sum(sum(row) for row in grid)

    # Generate user's moves
    user_moves = []
    visited = set()
    prev = None
    grid_copy = [row.copy() for row in grid]

    # Interactor's moves and user's responses
    for i in range(n * m):
        # Interactor's move (starting first)
        if i % 2 == 0:
            # Generate a valid move
            valid = False
            while not valid:
                x, y = random.randint(0, n-1), random.randint(0, m-1)
                if (x, y) not in visited:
                    valid = True
                    if grid_copy[x][y] > 0:
                        # Check adjacent to previous user's move if any
                        if prev is not None:
                            adjacent = False
                            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                                nx, ny = prev[0] + dx, prev[1] + dy
                                if 0 <= nx < n and 0 <= ny < m and grid_copy[nx][ny] > 0:
                                    adjacent = True
                                    break
                            if not adjacent:
                                valid = True
                    else:
                        valid = True
            user_moves.append((x, y))
            visited.add((x, y))
            prev = (x, y)
            grid_copy[x][y] = 0
        else:
            # User's move
            # Generate a valid move
            valid = False
            while not valid:
                x, y = random.randint(0, n-1), random.randint(0, m-1)
                if (x, y) not in visited:
                    valid = True
                    if prev is not None:
                        adjacent = False
                        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                            nx, ny = prev[0] + dx, prev[1] + dy
                            if 0 <= nx < n and 0 <= ny < m and grid_copy[nx][ny] > 0:
                                adjacent = True
                                break
                        if not adjacent:
                            valid = True
                    else:
                        valid = True
            if valid:
                user_moves.append((x, y))
                visited.add((x, y))
                prev = (x, y)
                grid_copy[x][y] = 0
            else:
                # This should not happen as per problem constraints
                pass

    # Validate the grid and user_moves
    # Basic checks
    if len(user_moves) != n * m // 2:
        print("Invalid number of moves")
        return

    # Check for duplicates in grid
    flattened_grid = [num for row in grid for num in row]
    if len(set(flattened_grid)) != n * m:
        print("Invalid grid: duplicates")
        return

    # Check if user's moves are valid
    for move in user_moves:
        x, y = move
        if not (0 <= x < n and 0 <= y < m):
            print("Invalid user move")
            return
        if grid[x][y] == 0:
            print("Invalid user move")
            return

    # Calculate user's score
    user_score = sum(grid[x][y] for x, y in user_moves)
    half_total = total_sum / 2
    if not (user_score < half_total):
        print("Invalid user score")
        return

    # Generate incorrect output
    incorrect_grid = [row.copy() for row in grid]
    incorrect_user_moves = user_moves.copy()

    # Modify incorrect_grid to have a duplicate and adjust user's moves
    i1, j1 = random.randint(0, n-1), random.randint(0, m-1)
    i2, j2 = random.randint(0, n-1), random.randint(0, m-1)
    while i1 == i2 and j1 == j2:
        i2, j2 = random.randint(0, n-1), random.randint(0, m-1)
    incorrect_grid[i1][j1], incorrect_grid[i2][j2] = incorrect_grid[i2][j2], incorrect_grid[i1][j1]

    # Adjust user's moves to include a cell adjacent to interactor's last move but not their own
    # This is a heuristic to create a subtle inconsistency
    # Find a cell adjacent to the last interactor's move but not to any of the user's previous moves
    interactor_last = None
    for move in user_moves:
        x, y = move
        if interactor_last is None:
            interactor_last = (x, y)
        else:
            # Check if current move is adjacent to the interactor's last move
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = interactor_last[0] + dx, interactor_last[1] + dy
                if 0 <= nx < n and 0 <= ny < m and grid[nx][ny] != 0:
                    # Create a valid move but adjust user's moves
                    # This part is heuristic and may not be valid
                    user_moves.remove((nx, ny))
                    user_moves.append((nx, ny))
                    break
        if len(user_moves) == n * m // 2:
            break

    # Ensure the user's moves are valid
    valid_user_moves = []
    for move in user_moves:
        x, y = move
        if 0 <= x < n and 0 <= y < m and grid[x][y] > 0:
            valid_user_moves.append(move)
    user_moves = valid_user_moves

    # Now, the user has a valid move sequence, but the grid is invalid
    print("Correct grid:")
    for row in grid:
        print(' '.join(map(str, row)))
    print("Incorrect user moves:")
    for x, y in user_moves:
        print(f"{x} {y}")
    print("Sum check failed (should be less than half):", user_score < half_total)
```

### Explanation
- **Grid Generation**: The grid is created with numbers 1 to 16, and two cells are duplicated to create an invalid grid.
- **User Moves**: The user's moves are generated to include a cell adjacent to the interactor's last move but not to any of the user's previous moves, creating a subtle inconsistency.
- **Validation Checks**: Basic checks are performed to ensure the grid and user moves are valid, but the grid is made invalid by including duplicates.
- **Output**: The grid and user moves are printed, with the grid being invalid due to duplicates and the user's score being less than half of the total sum, making it appear correct but actually incorrect.