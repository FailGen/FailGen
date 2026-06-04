To solve this problem, we need to determine the minimum number of operations Mashtali should perform to have a winning strategy in a game played on a tree structure. The solution involves computing the basis of the levels of the nodes using Gaussian elimination and ensuring the correct output is derived from this basis.

### Approach
1. **Tree Structure and Levels**: The tree is built on a grid where each cell (x, y) satisfies x & y = 0. The levels of the nodes are computed based on their distance from the root (0, 0).
2. **Basis Construction**: Using Gaussian elimination on the binary representations of the levels, we construct a basis. The size of this basis gives the minimum number of operations needed for Mashtali to win.
3. **Correct Output**: The correct output is the size of the basis, which is the number of linearly independent vectors in the binary space formed by the levels.

### Solution Code
```python
import sys
from collections import defaultdict

def get_level(x, y):
    level = 0
    while x > 0 or y > 0:
        if x & 1:
            x -= 1
        else:
            y -= 1
        x >>= 1
        y >>= 1
        level += 1
    return level

def solve():
    m = int(sys.stdin.readline())
    nodes = set()
    for _ in range(m):
        parts = sys.stdin.readline().split()
        x1, y1, x2, y2 = map(int, parts)
        nodes.add((x1, y1))
        nodes.add((x2, y2))
    
    levels = []
    for x, y in nodes:
        levels.append(get_level(x, y))
    
    basis = []
    levels_sorted = sorted(levels, reverse=True)
    
    for num in levels_sorted:
        x = num
        for b in basis:
            x = min(x, x ^ b)
        if x != 0:
            basis.append(x)
            basis.sort(reverse=True)
    
    print(len(basis))

if __name__ == "__main__":
    solve()
```

### Explanation
1. **Reading Input**: The input is read and parsed to extract the nodes involved in the game.
2. **Level Calculation**: For each node, the level is calculated using the `get_level` function, which determines the depth from the root (0, 0).
3. **Basis Construction**: The levels are processed in descending order using Gaussian elimination to form a basis of binary vectors. This basis is used to determine the rank, which is the minimum number of operations needed.
4. **Output**: The size of the basis, which is the rank, is printed as the result.

This approach ensures that the solution efficiently computes the required minimum operations using properties of linear algebra in binary space, ensuring Mashtali can determine a winning strategy.