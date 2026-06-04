To solve this problem, we need to compute the k-th smallest distance from the origin to the line formed by each pair of given points. The distance from the origin to a line defined by two points \((x1, y1)\) and \((x2, y2)\) can be calculated using the formula for the distance from a point to a line.

### Approach
1. **Reading Input:** The input consists of the number of points \( n \) and an integer \( k \), followed by the coordinates of each point. We need to read these points correctly.
2. **Calculating Distances:** For each pair of points, compute the distance from the origin to the line formed by these points using the formula:
   \[
   \text{distance} = \frac{|x2 \cdot y1 - x1 \cdot y2|}{\sqrt{(x2 - x1)^2 + (y2 - y1)^2}}
   \]
3. **Sorting Distances:** Store all computed distances in a list and sort this list in ascending order.
4. **Selecting the k-th Smallest Distance:** After sorting, the k-th smallest distance is found at the index \( k-1 \) in the sorted list.

### Solution Code
```python
import math

def line_distance(x1, y1, x2, y2):
    numerator = abs(x2 * y1 - x1 * y2)
    denominator = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
    return numerator / denominator

n, k = map(int, input().split())
points = []
for _ in range(n):
    x, y = map(int, input().split())
    points.append((x, y))

distances = []
for i in range(n):
    x1, y1 = points[i]
    for j in range(i + 1, n):
        x2, y2 = points[j]
        dist = line_distance(x1, y1, x2, y2)
        distances.append(dist)

distances.sort()
print("{0:.9f}".format(distances[k-1]))
```

### Explanation
1. **Reading Input:** The code reads the number of points \( n \) and the integer \( k \). It then reads each point's coordinates and stores them in a list.
2. **Calculating Distances:** For each pair of points, the distance from the origin to the line formed by these points is calculated using the formula. This involves computing the numerator and denominator separately to avoid floating-point precision issues.
3. **Sorting and Selecting:** After computing all distances, they are stored in a list and sorted. The k-th smallest distance is accessed by indexing the sorted list at position \( k-1 \) and printed with a precision of 9 decimal places.

This approach ensures that we efficiently compute and sort the distances, allowing us to quickly find the k-th smallest distance as required.