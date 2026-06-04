To solve this problem, we need to determine the longest increasing subsequence (LIS) of a given permutation. The LIS is a sequence of values that are strictly increasing and can be derived by deleting some elements from the permutation without changing the order of the remaining elements.

### Approach
The problem can be efficiently solved using a well-known algorithm to compute the LIS in O(n log n) time complexity. The algorithm maintains a list where each element represents the smallest possible tail value of all increasing subsequences of a given length encountered so far. Here's a step-by-step breakdown of the approach:

1. **Initialize an empty list**: This list will keep track of the smallest possible tail values for increasing subsequences of various lengths.
2. **Iterate through each element** of the permutation:
   - **Binary search**: For each element, use binary search to find the position in the list where this element can replace an existing element to potentially form a longer subsequence.
   - **Update the list**: If the element is larger than all elements in the list, append it. Otherwise, replace the first element in the list that is greater than or equal to the current element with the current element.
3. **Result**: The length of the list at the end of the iteration gives the length of the longest increasing subsequence.

### Solution Code
```python
import bisect

def compute_lis_length(arr):
    tails = []
    for num in arr:
        idx = bisect.bisect_left(tails, num)
        if idx == len(tails):
            tails.append(num)
        else:
            tails[idx] = num
    return len(tails)

# Read multiple test cases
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
    # Compute LIS length
    lis_length = compute_lis_length(a)
    print(lis_length)
```

### Explanation
- **Reading Input**: The input is read all at once for efficiency, especially given the constraints.
- **Processing Each Test Case**: For each test case, the permutation is read, and the LIS length is computed using the `compute_lis_length` function.
- **Efficient LIS Calculation**: The `compute_lis_length` function uses a list to keep track of the smallest possible tail values for increasing subsequences of various lengths. This allows us to efficiently determine the LIS length using binary search, resulting in an overall time complexity of O(n log n).

This approach ensures that we handle the problem efficiently even for the upper constraint of n = 15000, providing the correct result in a reasonable time frame.