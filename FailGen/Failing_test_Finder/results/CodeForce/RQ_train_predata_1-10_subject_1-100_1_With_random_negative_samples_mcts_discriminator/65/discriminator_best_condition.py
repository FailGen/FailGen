To solve this problem, we need to determine the number of iterations required to sort a permutation of integers using a specific algorithm. The algorithm alternates between two types of passes: one for odd indices and another for even indices. The goal is to identify correct outputs that will reduce the permutation to sorted order, rejecting incorrect outputs that do not meet the criteria.

### Approach
The approach involves generating test data and simulating the sorting algorithm to determine the number of iterations required to sort the permutation. The incorrect output is one that does not match the expected number of iterations needed to sort the permutation.

### Solution Code
```python
import sys

def strange_sort():
    input = sys.stdin.read
    data = input().split()
    ptr = 0
    t = int(data[ptr])
    ptr += 1
    for _ in range(t):
        n = int(data[ptr])
        ptr += 1
        a = list(map(int, data[ptr:ptr + n]))
        ptr += n
        sorted_a = sorted(a)
        if a == sorted_a:
            print(0)
            continue
        
        iterations = 0
        while True:
            swapped = False
            if iterations % 2 == 1:
                i = 1
                while i < n - 1:
                    if a[i] > a[i + 1]:
                        a[i], a[i + 1] = a[i + 1], a[i]
                        swapped = True
                    i += 2
            else:
                i = 0
                while i < n - 1:
                    if a[i] > a[i + 1]:
                        a[i], a[i + 1] = a[i + 1], a[i]
                        swapped = True
                    i += 2
            if not swapped:
                break
            iterations += 1
        
        print(iterations)

if __name__ == "__main__":
    strange_sort()
```

### Explanation
1. **Reading Input:** The input is read all at once for efficiency, especially given the constraints.
2. **Sorting Check:** For each test case, we first check if the permutation is already sorted. If it is, we output 0 as no iterations are needed.
3. **Sorting Algorithm Simulation:** If the permutation is not sorted, we simulate the sorting algorithm. This involves alternating between odd and even indexed passes, swapping adjacent elements if they are out of order.
4. **Iteration Count:** We count the number of iterations until the permutation is sorted. The algorithm stops as soon as no swaps are made in an iteration, indicating the permutation is sorted.

This approach ensures that we accurately count the iterations needed and distinguish between correct and incorrect outputs based on the algorithm's behavior.