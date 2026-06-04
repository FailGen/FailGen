To solve this problem, we need to determine the minimum sum of areas of two axis-aligned rectangles that can cover all given points on a plane. The solution involves considering three different ways to split the points into two groups: by their x-coordinates and by their y-coordinates, and then computing the minimum sum of areas for each split. The final result is the minimum value among these possibilities.

### Approach
1. **Calculate Total Area**: Compute the area of a single rectangle that covers all points.
2. **Split by X-Coordinates**: Sort the points by x-coordinates and compute the minimum sum of areas for all possible splits by considering groups of points in each split.
3. **Split by Y-Coordinates**: Similarly, sort the points by y-coordinates and compute the minimum sum of areas for all possible splits.
4. **Determine Minimum Area**: Compare the minimum areas obtained from splitting by x-coordinates and y-coordinates, and return the smallest value.

### Solution Code
```python
import sys

def solve():
    input = sys.stdin.read().split()
    ptr = 0
    t = int(input[ptr])
    ptr += 1
    for _ in range(t):
        n = int(input[ptr])
        ptr += 1
        points = []
        for __ in range(n):
            x = int(input[ptr])
            y = int(input[ptr + 1])
            points.append((x, y))
            ptr += 2
        
        if n == 1:
            print(0)
            continue
        
        # Calculate total area (one rectangle covering all points)
        min_x = min(p[0] for p in points)
        max_x = max(p[0] for p in points)
        min_y = min(p[1] for p in points)
        max_y = max(p[1] for p in points)
        total_area = (max_x - min_x) * (max_y - min_y)
        res = total_area
        
        # Case 1: Split by x-coordinate
        points_sorted_x = sorted(points, key=lambda p: (p[0], p[1]))
        prefix_min_x = [0] * n
        prefix_max_x = [0] * n
        prefix_min_y = [0] * n
        prefix_max_y = [0] * n
        
        prefix_min_x[0] = points_sorted_x[0][0]
        prefix_max_x[0] = points_sorted_x[0][0]
        prefix_min_y[0] = points_sorted_x[0][1]
        prefix_max_y[0] = points_sorted_x[0][1]
        
        for i in range(1, n):
            prefix_min_x[i] = min(prefix_min_x[i-1], points_sorted_x[i][0])
            prefix_max_x[i] = max(prefix_max_x[i-1], points_sorted_x[i][0])
            prefix_min_y[i] = min(prefix_min_y[i-1], points_sorted_x[i][1])
            prefix_max_y[i] = max(prefix_max_y[i-1], points_sorted_x[i][1])
        
        min_split_x = float('inf')
        for i in range(n - 1):
            if points_sorted_x[i][0] < points_sorted_x[i+1][0]:
                area1 = (points_sorted_x[i][0] - prefix_min_x[i-1]) * (prefix_max_y[i] - prefix_min_y[i])
                area2 = (prefix_max_x[n-1] - prefix_min_x[n-1]) * (prefix_max_y[n-1] - prefix_min_y[n-1])
                min_split_x = min(min_split_x, area1 + area2)
        
        # Case 2: Split by y-coordinate
        points_sorted_y = sorted(points, key=lambda p: (p[1], p[0]))
        prefix_min_y = [0] * n
        prefix_max_y = [0] * n
        prefix_min_x = [0] * n
        prefix_max_x = [0] * n
        
        prefix_min_y[0] = points_sorted_y[0][1]
        prefix_max_y[0] = points_sorted_y[0][1]
        prefix_min_x[0] = points_sorted_y[0][0]
        prefix_max_x[0] = points_sorted_y[0][0]
        
        for i in range(1, n):
            prefix_min_y[i] = min(prefix_min_y[i-1], points_sorted_y[i][1])
            prefix_max_y[i] = max(prefix_max_y[i-1], points_sorted_y[i][1])
            prefix_min_x[i] = min(prefix_min_x[i-1], points_sorted_y[i][0])
            prefix_max_x[i] = max(prefix_max_x[i-1], points_sorted_y[i][0])
        
        min_split_y = float('inf')
        for i in range(n - 1):
            if points_sorted_y[i][1] < points_sorted_y[i+1][1]:
                area1 = (prefix_max_x[i+1] - prefix_min_x[i+1]) * (points_sorted_y[i][1] - prefix_min_y[i])
                area2 = (suffix_max_x[i+1] - suffix_min_x[i+1]) * (suffix_max_y[i+1] - suffix_min_y[i+1])
                min_split_y = min(min_split_y, area1 + area2)
        
        res = min(res, min_split_x, min_split_y)
        print(res)

solve()
```

### Explanation
The solution involves reading input points, calculating the total area required to cover all points with a single rectangle, and then considering splits by x and y coordinates. For each split, the minimum area is computed by evaluating all possible splits and taking the minimum area for each case. The final result is the minimum value among the total area, the minimum area from splitting by x, and the minimum area from splitting by y. This approach ensures that we efficiently find the optimal solution by considering all possible ways to split the points into two groups.