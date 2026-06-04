To solve this problem, we need to determine the minimum sum of areas of two axis-aligned rectangles that can cover all given points on a plane. The approach involves considering both vertical and horizontal splits to find the optimal solution.

### Approach
1. **Calculate the Total Bounding Box Area**: Compute the area of the minimum bounding box that covers all points. This serves as a baseline for comparison with other potential splits.
2. **Split by X-Coordinates**: Sort the points based on their x-coordinates and consider each possible split point. For each split, compute the areas of the two resulting rectangles and keep track of the minimum sum of these areas.
3. **Split by Y-Coordinates**: Similarly, sort the points based on their y-coordinates and consider each possible split point. Compute the areas of the two resulting rectangles for each split and keep track of the minimum sum of these areas.
4. **Determine the Minimum Area**: The final result is the minimum value among the total bounding box area, the minimum sum from the x-split, and the minimum sum from the y-split.

### Solution Code
```python
import sys

def solve():
    input = sys.stdin.read
    data = input().split()
    ptr = 0
    t = int(data[ptr])
    ptr += 1
    for _ in range(t):
        n = int(data[ptr])
        ptr += 1
        points = []
        for __ in range(n):
            x = int(data[ptr])
            y = int(data[ptr + 1])
            ptr += 2
            points.append((x, y))
        if n == 1:
            print(0)
            continue
        
        # Calculate the total area as the bounding box
        min_x = min(p[0] for p in points)
        max_x = max(p[0] for p in points)
        min_y = min(p[1] for p in points)
        max_y = max(p[1] for p in points)
        total_area = (max_x - min_x) * (max_y - min_y)
        
        # Function to compute prefix min and max for sorting
        def compute_prefix_suffix(sorted_list):
            n = len(sorted_list)
            prefix_min = [0] * n
            prefix_max = [0] * n
            suffix_min = [0] * n
            suffix_max = [0] * n
            
            prefix_min[0] = sorted_list[0][1]
            prefix_max[0] = sorted_list[0][1]
            for i in range(1, n):
                prefix_min[i] = min(prefix_min[i-1], sorted_list[i][1])
                prefix_max[i] = max(prefix_max[i-1], sorted_list[i][1])
            
            suffix_min[-1] = sorted_list[-1][1]
            suffix_max[-1] = sorted_list[-1][1]
            for i in range(n-2, -1, -1):
                suffix_min[i] = min(suffix_min[i+1], sorted_list[i][1])
                suffix_max[i] = max(suffix_max[i+1], sorted_list[i][1])
            
            return prefix_min, prefix_max, suffix_min, suffix_max
        
        # Split by x
        points_sorted_x = sorted(points, key=lambda p: (p[0], p[1]))
        prefix_min_x, prefix_max_x, suffix_min_x, suffix_max_x = compute_prefix_suffix(points_sorted_x)
        min_split_x = float('inf')
        for i in range(n-1):
            if points_sorted_x[i][0] < points_sorted_x[i+1][0]:
                area1 = (points_sorted_x[i][0] - points_sorted_x[0][0]) * (suffix_max_x[i] - suffix_min_x[i])
                area2 = (points_sorted_x[-1][0] - points_sorted_x[i+1][0]) * (suffix_max_x[i+1] - suffix_min_x[i+1])
                current_sum = area1 + area2
                if current_sum < min_split_x:
                    min_split_x = current_sum
        
        # Split by y
        points_sorted_y = sorted(points, key=lambda p: (p[1], p[0]))
        prefix_min_y, prefix_max_y, suffix_min_y, suffix_max_y = compute_prefix_suffix(points_sorted_y)
        min_split_y = float('inf')
        for i in range(n-1):
            if points_sorted_y[i][1] < points_sorted_y[i+1][1]:
                area1 = (suffix_max_y[i] - suffix_min_y[i]) * (points_sorted_y[i+1][0] - points_sorted_y[0][0])
                area2 = (suffix_max_y[i+1] - suffix_min_y[i+1]) * (points_sorted_y[-1][0] - points_sorted_y[i+1][0])
                current_sum = area1 + area2
                if current_sum < min_split_y:
                    min_split_y = current_sum
        
        res = min(total_area, min_split_x, min_split_y)
        print(res)
        
solve()
```

### Explanation
1. **Reading Input**: The input is read in one go for efficiency, especially given the constraints.
2. **Total Bounding Box Area**: The area of the smallest rectangle that can cover all points is computed using the minimum and maximum x and y coordinates.
3. **Prefix and Suffix Arrays**: These arrays help efficiently compute the minimum and maximum y and x values for any split point, which is crucial for determining the areas of the resulting rectangles after a split.
4. **Splitting by X and Y**: For each possible split point, the areas of the resulting rectangles are computed, and the minimum sum of these areas is tracked.
5. **Result Calculation**: The minimum area from the total bounding box and the splits is determined and printed as the result.

This approach ensures that we efficiently find the optimal solution by considering all potential splits and leveraging sorting and prefix/suffix arrays for quick calculations.