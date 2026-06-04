To solve this problem, we need to determine the length of the longest increasing subsequence (LIS) of a given permutation of integers from 1 to n. The LIS is calculated based on the sequence formed by the cells after all steps are completed.

### Approach
The key insight is that the sequence formed by the cells after all steps is a permutation of the given input. The longest increasing subsequence (LIS) of a permutation can be efficiently computed using a dynamic programming approach with binary search, which has a time complexity of O(n log n). This approach is suitable for the given constraints.

The function provided in the problem reads the permutation, computes the LIS using the described method, and returns the length of the LIS. This method is both correct and efficient.

### Solution Code
```python
import bisect

def solve():
    import sys
    input = sys.stdin.read().split()
    ptr = 0
    t = int(input[ptr])
    ptr += 1
    for _ in range(t):
        n = int(input[ptr])
        ptr += 1
        a = list(map(int, input[ptr:ptr + n]))
        ptr += n
        
        tails = []
        for num in a:
            idx = bisect.bisect_left(tails, num)
            if idx == len(tails):
                tails.append(num)
            else:
                tails[idx] = num
        print(len(tails))
solve()
```

### Explanation
1. **Reading Input:** The input is read in one go for efficiency, especially given the constraints. The input is split into a list of strings for easy processing.
2. **Processing Each Test Case:** For each test case, the permutation `a` is read.
3. **Computing LIS:** The LIS is computed using a dynamic programming approach where `tails` keeps track of the smallest possible tail values for increasing subsequences of various lengths. For each number in the permutation, we find its position in `tails` using binary search and update `tails` accordingly.
4. **Output:** The length of `tails` at the end of processing gives the length of the LIS, which is printed as the result.

This approach ensures that we efficiently compute the LIS for each permutation, adhering to the problem constraints and providing the correct result.