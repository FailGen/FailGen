To solve this problem, we need to determine the sum of the values of all non-empty subsets of stars in a given grid. Each subset's value is defined as the minimum number of galaxies required to form connected components within that subset. The solution involves computing the sum based on the connected components of the grid.

### Approach
1. **Identify Connected Components**: The grid is divided into connected components where each component consists of stars that are directly or indirectly connected. Each connected component is processed separately.
2. **Compute Contribution of Each Component**: For each connected component of size `k`, the contribution to the total sum is computed using a recurrence relation. The recurrence relation is defined as:
   - `f(1) = 1`
   - `f(k) = 2 * f(k-1) + (k - 1)` for `k > 1`
3. **Sum Contributions**: The total sum is the sum of contributions from all connected components.

### Solution Code
```python
def solve():
    import sys
    input = sys.stdin.read
    data = input().split()
    idx = 0
    t = int(data[idx])
    idx += 1
    for _ in range(t):
        n = int(data[idx])
        idx +=1
        grid = data[idx:idx+n]
        idx +=n
        stars = []
        for i in range(n):
            row = grid[i]
            for j in range(n):
                if row[j] == '1':
                    stars.append((i, j))
        if not stars:
            print(0)
            continue
        # Compute connected components
        visited = [[False for _ in range(n)] for __ in range(n)]
        components = []
        for i in range(n):
            for j in range(n):
                if grid[i][j] == '1' and not visited[i][j]:
                    q = [(i, j)]
                    visited[i][j] = True
                    comp = []
                    while q:
                        x, y = q.pop(0)
                        comp.append((x, y))
                        for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < n and 0 <= ny < n:
                                if grid[nx][ny] == '1' and not visited[nx][ny]:
                                    visited[nx][ny] = True
                                    q.append((nx, ny))
                    components.append(comp)
        # Compute f(k) for each component
        def compute_f(k):
            if k == 0:
                return 0
            if k == 1:
                return 1
            res = 1
            for i in range(2, k+1):
                res = 2 * res + (i-1)
            return res
        total = 0
        for comp in components:
            k = len(comp)
            total += compute_f(k)
        print(total % 10**9 + 7)

if __name__ == "__main__":
    solve()
```

### Explanation
1. **Reading Input**: The input is read and parsed into a grid format where each test case is processed individually.
2. **Finding Connected Components**: Using BFS, each connected component of stars is identified and stored.
3. **Computing Contributions**: For each connected component, the size `k` is determined, and the contribution to the total sum is computed using the defined recurrence relation.
4. **Summing Contributions**: The contributions from all connected components are summed up to get the final result, which is then printed modulo `10^9 + 7`.

This approach ensures that the sum is computed efficiently and correctly based on the structure of the grid and the properties of connected components.