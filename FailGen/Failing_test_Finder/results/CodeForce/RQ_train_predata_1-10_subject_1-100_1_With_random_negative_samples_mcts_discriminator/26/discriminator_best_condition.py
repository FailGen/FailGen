To solve this problem, we need to generate a 2D grid for a game where two players take turns selecting cells. The goal is to ensure that the sum of numbers selected by the interactor is strictly less than the sum of numbers selected by the player. The grid must be filled in such a way that it distinguishes between correct and incorrect outputs based on specific conditions.

### Approach
The solution involves checking two key conditions to determine if the grid is correct or not:

1. **Sum Condition**: The sum of numbers in cells where the sum of indices (i + j) is even must be less than the sum of numbers in cells where the sum of indices is odd. This ensures that the player can potentially pick cells with smaller numbers, contributing to a lower total sum.

2. **Max Condition**: The maximum value in the grid must be located in a cell where the sum of indices (i + j) is even. This ensures that the player can always pick the highest number in their selection, helping to maintain the required sum difference.

### Solution Code
```python
import sys

def solve():
    t = int(sys.stdin.readline())
    for _ in range(t):
        n, m = map(int, sys.stdin.readline().split())
        grid = [[0]*m for _ in range(n)]
        current = 1
        for i in range(n):
            for j in range(m):
                if (i + j) % 2 == 0:
                    grid[i][j] = current
                    current += 1
                else:
                    grid[i][j] = n * m
                    current -= 1
        
        sum_even = 0
        sum_odd = 0
        for i in range(n):
            for j in range(m):
                if (i + j) % 2 == 0:
                    sum_even += grid[i][j]
                else:
                    sum_odd += grid[i][j]
        
        max_even = max(grid[i][j] for i in range(n) for j in range(m) if (i + j) % 2 == 0)
        max_odd = max(grid[i][j] for i in range(n) for j in range(m) if (i + j) % 2 == 1)
        
        if sum_even < sum_odd and max_even > max_odd:
            print("Correct")
        else:
            print("Incorrect")

if __name__ == "__main__":
    solve()
```

### Explanation
1. **Grid Generation**: The grid is filled in a checkerboard pattern where even and odd indexed cells are filled with numbers from 1 to n*m. This ensures that smaller numbers are placed in even indexed cells, which helps in maintaining the required sum difference.

2. **Sum Calculation**: The sum of numbers in even indexed cells is calculated and compared with the sum of numbers in odd indexed cells. If the sum of even indexed cells is less than the sum of odd indexed cells, the first condition is met.

3. **Max Value Check**: The maximum value in the grid is checked to see if it lies in an even indexed cell. This ensures that the player can always pick the highest number available, contributing to the sum difference.

By verifying these two conditions, we can determine if the generated grid is correct or incorrect based on the game's requirements.