To solve this problem, we need to determine the correct output from a list of computed distances between pairs of points. The correct output is the k-th smallest distance among all possible pairwise distances. 

### Approach
The approach involves computing all pairwise distances between the given points, sorting these distances, and selecting the k-th smallest distance. This is done by iterating through each pair of points, computing the distance using the formula for the distance from a point to the origin, and collecting these distances in a list. The list is then sorted, and the k-th smallest distance is returned.

### Solution Code
```python
import sys
from itertools import combinations

def line_distance(x1, y1, x2, y2):
    numerator = abs((y2 - y1) * x1 - (x2 - x1) * y1)
    denominator = ((y2 - y1)**2 + (x2 - x1)**2)**0.5
    if denominator == 0:
        return 0.0
    return numerator / denominator

def main():
    input_lines = sys.stdin.read().splitlines()
    n, k = map(int, input_lines[0].split())
    points = []
    for line in input_lines[1:n+1]:
        x, y = map(int, line.split())
        points.append((x, y))
    
    distances = []
    for (p1, p2) in combinations(points, 2):
        d = line_distance(p1[0], p1[1], p2[0], p2[1])
        distances.append(d)
    
    distances.sort()
    print("{0:.9f}".format(distances[k-1]))

if __name__ == "__main__":
    main()
```

### Explanation
1. **Reading Input:** The input is read from standard input, where the first line contains the number of points `n` and the index `k`. The subsequent lines contain the coordinates of the points.
2. **Computing Distances:** For each pair of points, the distance is computed using the formula for the distance from a point to the origin. This formula is derived from the Euclidean distance formula.
3. **Sorting Distances:** All computed distances are collected into a list and sorted in non-decreasing order.
4. **Selecting the k-th Smallest Distance:** The k-th smallest distance is selected from the sorted list and printed with a precision of 9 decimal places.

This approach ensures that we correctly identify the k-th smallest distance by leveraging computational geometry and sorting, providing an efficient and clear solution to the problem.